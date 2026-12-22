# Compatibility

Statuses: **Tested** (run while building this skill, 2026-12-22), **Documented, not tested**, **Conceptual**.

## Matrix

| Item | Version | Status |
|---|---|---|
| Remotion render, still (`@remotion/cli`, `@remotion/fonts`, `@remotion/gsap`) | 4.0.551 | Tested on Windows 11 with installed Chrome (`--chrome-mode=chrome-for-testing`) |
| Remotion with its own downloaded Headless Shell | 4.0.551 | Documented, not tested |
| Remotion on macOS or Linux, Lambda | 4.0.x | Documented, not tested |
| React | 19.3.1 | Tested |
| GSAP (timeline, stagger, position parameter) | 3.15.1 | Tested |
| Remotion Studio (`npm run studio`) | 4.0.551 | Documented, not tested (no windows were opened) |
| `capture_timeline.mjs` with `playwright-core` 1.66.1, channel `chrome` | Node 26.15.1 | Tested on Windows |
| `capture_timeline.mjs` with channel `msedge`, or on macOS or Linux | | Documented, not tested |
| ProRes 4444 and VP9 alpha export | Remotion 4.0.551 | Tested (stream inspected, not opened in an editor) |
| FFmpeg and ffprobe for checks and previews | 9.1 | Tested |
| Older FFmpeg (6, 7, 8) | | Documented, not tested |
| Python planners and checks | 3.13 | Tested |
| Python 3.10-3.12 | | Conceptual |
| `@remotion/transitions`, `@remotion/motion-blur`, `@remotion/google-fonts`, `calculateMetadata` | 4.0.x | Documented, not tested |
| `social-9x16-working` margins | | Conceptual: widely reported, not confirmed by a platform document |

Remotion 5.0 changes some defaults (its documentation names premounting in the Player, font validation in `fitText`, failing on invalid props, and licence terms). This skill targets 4.x.

## Licences

Check the current text before relying on this summary; it is not legal advice.

**Remotion** is source-available under its own licence, not an open-source licence.

- Free License: individuals; for-profit organisations with up to 3 employees; non-profits (its FAQ says some kinds, such as government bodies and educational institutions, need written permission); evaluation.
- Otherwise a Company License is required. At the time of checking, the FAQ listed Remotion for Creators at 25 US dollars per person per month, Remotion for Automators (programmatic rendering) at 0.01 per render, a minimum of 100 per month, and Enterprise from 500 per month.
- Agency work where the client receives only the video: the agency's headcount counts. If the client owns or runs the Remotion project, the headcounts are combined.

**GSAP** 3.15.x: distributed under GreenSock's "standard no charge licence", which covers commercial use and includes the former members-only plugins. It prohibits use in no-code visual animation building tools that compete with Webflow's. It is not an OSI licence either.

**`@remotion/gsap`** declares MIT in its own package file but depends on `remotion`, so the Remotion terms still apply to the project.

**Inter** (used by the examples through `@fontsource/inter`, not copied into this repository): SIL Open Font License 1.1.

If Remotion's terms do not fit, the plain GSAP capture path renders video without it.
