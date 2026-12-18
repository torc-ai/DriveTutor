// Colour theme, chosen when the video is bundled: set REMOTION_THEME=torc for the Torc brand palette
// (src/themes/torc.ts), REMOTION_THEME=site for the website's sage + teal (src/themes/site.ts), REMOTION_THEME=torc-dark for its charcoal variant (src/themes/torc-dark.ts); anything else, or nothing, gives soft-creative-agency (src/themes/soft-creative-agency.ts).
// The two files differ only in colour tokens; layout, type and timing are shared.
import * as softCreativeAgency from './themes/soft-creative-agency';
import * as torc from './themes/torc';
import * as torcDark from './themes/torc-dark';
import * as site from './themes/site';

const T = process.env.REMOTION_THEME === 'site' ? site : process.env.REMOTION_THEME === 'torc' ? torc : process.env.REMOTION_THEME === 'torc-dark' ? torcDark : softCreativeAgency;

export const {SG, INTER, MONO, ARROW, C, TYPE, ty, R, SW, FX, W, H, SAFE_BOTTOM} = T;
