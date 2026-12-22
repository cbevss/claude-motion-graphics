// Inter (SIL Open Font License 1.1) from the @fontsource package, bundled by webpack,
// so renders do not depend on fonts installed on the machine or on the network.
import {loadFont} from '@remotion/fonts';
import regular from '@fontsource/inter/files/inter-latin-400-normal.woff2';
import semibold from '@fontsource/inter/files/inter-latin-600-normal.woff2';
import extrabold from '@fontsource/inter/files/inter-latin-800-normal.woff2';

export const FONT = 'InterLocal';
for (const [url, weight] of [[regular, '400'], [semibold, '600'], [extrabold, '800']]) {
  loadFont({family: FONT, url, weight});
}
