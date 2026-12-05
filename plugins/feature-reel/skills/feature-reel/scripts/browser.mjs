// Launch a Chromium-family browser on Windows, macOS or Linux for the reel scripts.
// Order: CHROME_PATH (an explicit executable), installed Google Chrome, Microsoft Edge (always on Windows),
// then Playwright's own Chromium (`npx playwright install chromium`).
import {chromium} from 'playwright';

export async function launch(opts = {}) {
  if (process.env.CHROME_PATH) return chromium.launch({...opts, executablePath: process.env.CHROME_PATH});
  const errors = [];
  for (const channel of ['chrome', 'msedge']) {
    try { return await chromium.launch({...opts, channel}); } catch (e) { errors.push(`${channel}: ${e.message.split('\n')[0]}`); }
  }
  try { return await chromium.launch(opts); } catch (e) {
    errors.push(`bundled chromium: ${e.message.split('\n')[0]}`);
    throw new Error('No browser found. Install Google Chrome, set CHROME_PATH to a Chrome/Chromium executable, ' +
      'or run `npx playwright install chromium`.\n  ' + errors.join('\n  '));
  }
}
