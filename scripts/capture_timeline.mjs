#!/usr/bin/env node
// Deterministic frame capture of an HTML or GSAP composition in headless Chrome.
//
// The page must define window.composition = {width, height, fps, durationInFrames,
// ready: Promise (optional), seek(frame)}. seek() must set the whole visual state
// for that frame; nothing may depend on the clock or on earlier frames.
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {createReadStream, existsSync, mkdirSync, statSync, writeFileSync} from 'node:fs';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';

const HELP = `Usage: node capture_timeline.mjs <page.html> <output> [options]

output   .mp4 (H.264, bt709), .mov (ProRes 4444 with alpha) or a directory for PNG frames

Options:
  --root <dir>       folder served to the page; must contain it (default: current directory)
  --scale <n>        device scale factor, for example 0.5 (default: 1)
  --frames <a-b>     inclusive frame range (default: all)
  --channel <name>   playwright-core browser channel: chrome or msedge (default: chrome)
  --reverse          capture the last frame first, to expose order-dependent seek code
  --ffmpeg <path>    ffmpeg executable (default: FFMPEG or ffmpeg on PATH)

playwright-core is resolved from the current directory: run "npm install" there first.
Exit codes: 0 ok, 1 capture failed, 2 bad arguments.`;

// FFmpeg takes colour tags from the frames, so set them on the frames, not only on the output.
const TAGS = 'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709';

const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2', '.woff': 'font/woff'};

function usage(message) {
  console.error(`error: ${message}\n\n${HELP}`);
  process.exit(2);
}

let parsed;
try {
  parsed = parseArgs({allowPositionals: true, options: {
    help: {type: 'boolean', short: 'h'}, root: {type: 'string'}, scale: {type: 'string', default: '1'},
    frames: {type: 'string'}, channel: {type: 'string', default: 'chrome'}, reverse: {type: 'boolean'},
    ffmpeg: {type: 'string'}}});
} catch (error) {
  usage(error.message);
}
const {values, positionals} = parsed;
if (values.help) {
  console.log(HELP);
  process.exit(0);
}
if (positionals.length !== 2) usage('give a page and an output');

const root = path.resolve(values.root ?? '.');
const page = path.resolve(positionals[0]);
const output = path.resolve(positionals[1]);
const scale = Number(values.scale);
if (!existsSync(page)) usage(`page not found: ${positionals[0]}`);
if (path.relative(root, page).startsWith('..')) usage('the page must be inside --root');
if (!(scale > 0 && scale <= 4)) usage('--scale must be above 0 and at most 4');

let chromium;
try {
  ({chromium} = createRequire(path.join(process.cwd(), 'package.json'))('playwright-core'));
} catch {
  usage('playwright-core is not installed here; run "npm install playwright-core" in the current directory');
}

const server = createServer((request, response) => {
  const file = path.join(root, decodeURIComponent(new URL(request.url, 'http://localhost').pathname));
  if (path.relative(root, file).startsWith('..') || !existsSync(file) || !statSync(file).isFile()) {
    response.writeHead(404).end();
    return;
  }
  response.writeHead(200, {'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream'});
  createReadStream(file).pipe(response);
});
server.listen(0, '127.0.0.1');
await once(server, 'listening');

let browser;
let encoder;
const errors = [];
try {
  // --disable-gpu: with GPU raster, gradients came out one level different from run to run.
  browser = await chromium.launch({channel: values.channel, headless: true,
    args: ['--force-color-profile=srgb', '--font-render-hinting=none', '--disable-gpu']});
  const probe = await browser.newPage();
  probe.on('pageerror', (error) => errors.push(error.message));
  const url = `http://127.0.0.1:${server.address().port}/` +
    path.relative(root, page).split(path.sep).map(encodeURIComponent).join('/');
  await probe.goto(url);
  await probe.waitForFunction(() => window.composition, null, {timeout: 10000}).catch(() => {
    throw new Error(`the page never set window.composition. ${errors.join(' | ')}`);
  });
  const info = await probe.evaluate(() => {
    const {width, height, fps, durationInFrames} = window.composition;
    return {width, height, fps, durationInFrames};
  });
  for (const [key, value] of Object.entries(info)) {
    if (!(value > 0)) throw new Error(`window.composition.${key} must be a positive number`);
  }
  await probe.close();

  const view = await browser.newPage({viewport: {width: info.width, height: info.height}, deviceScaleFactor: scale});
  view.on('pageerror', (error) => errors.push(error.message));
  // A missing font or image does not throw in the page; it silently renders as something else.
  view.on('response', (response) => {
    if (response.status() >= 400 && !response.url().endsWith('/favicon.ico')) {
      errors.push(`${response.status()} ${decodeURIComponent(new URL(response.url()).pathname)}`);
    }
  });
  await view.goto(url);
  await view.waitForFunction(() => window.composition);
  await view.evaluate(async () => {
    await window.composition.ready;
    await document.fonts.ready;
  });

  const [first, last] = values.frames ? values.frames.split('-').map(Number) : [0, info.durationInFrames - 1];
  if (!(Number.isInteger(first) && Number.isInteger(last) && first >= 0 && last >= first &&
        last < info.durationInFrames)) {
    throw new Error(`--frames must be a-b within 0-${info.durationInFrames - 1}`);
  }
  const order = Array.from({length: last - first + 1}, (_, i) => first + i);
  if (values.reverse) order.reverse();

  const extension = path.extname(output).toLowerCase();
  const alpha = extension !== '.mp4';
  const shots = new Map();
  const shoot = async (frame) => {
    await view.evaluate(async (f) => {
      // Only await real promises: a GSAP timeline is "thenable", and awaiting the
      // value of tl.seek() would wait for the timeline to finish playing, forever.
      const result = window.composition.seek(f);
      if (result instanceof Promise) await result;
      // Two animation frames so layout and paint have happened before the screenshot.
      await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }, frame);
    return view.screenshot({type: 'png', omitBackground: alpha});
  };

  if (extension !== '.mp4' && extension !== '.mov') {
    mkdirSync(output, {recursive: true});
    for (const frame of order) {
      writeFileSync(path.join(output, `frame-${String(frame).padStart(5, '0')}.png`), await shoot(frame));
    }
  } else {
    mkdirSync(path.dirname(output), {recursive: true});
    const codec = extension === '.mp4'
      ? ['-vf', `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,${TAGS}`, '-c:v', 'libx264', '-crf', '16',
         '-preset', 'medium', '-movflags', '+faststart']
      : ['-vf', `scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le,${TAGS}`, '-c:v', 'prores_ks',
         '-profile:v', '4444'];
    encoder = spawn(values.ffmpeg ?? process.env.FFMPEG ?? 'ffmpeg', ['-v', 'error', '-y',
      '-f', 'image2pipe', '-framerate', String(info.fps), '-c:v', 'png', '-i', '-', ...codec,
      output],
      {stdio: ['pipe', 'ignore', 'inherit']});
    const finished = new Promise((resolve, reject) => {
      encoder.on('error', (error) => reject(new Error(`cannot start ffmpeg: ${error.message}`)));
      encoder.on('close', resolve);
    });
    finished.catch(() => {});
    encoder.stdin.on('error', () => {});
    const write = async (data) => {
      if (!encoder.stdin.write(data)) await Promise.race([once(encoder.stdin, 'drain'), finished]);
    };
    // Frames are encoded in timeline order even when captured backwards.
    let next = first;
    for (const frame of order) {
      shots.set(frame, await shoot(frame));
      while (shots.has(next)) {
        await write(shots.get(next));
        shots.delete(next);
        next += 1;
      }
    }
    encoder.stdin.end();
    const code = await finished;
    if (code !== 0) throw new Error(`ffmpeg exited with code ${code}`);
  }
  if (errors.length) throw new Error(`the page reported errors: ${errors.join(' | ')}`);
  console.log(`captured ${order.length} frames at ${info.width * scale}x${info.height * scale}, ${info.fps} fps`);
} catch (error) {
  const detail = errors.filter((text) => !error.message.includes(text));
  console.error(`error: ${[error.message, ...detail].join(' | ')}`);
  process.exitCode = 1;
  encoder?.stdin.destroy();
} finally {
  await browser?.close();
  server.close();
}
