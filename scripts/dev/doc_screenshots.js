// README artwork and rendering proofs come from the actual WOFF2 in the specimen.
'use strict';
const { chromium } = require('playwright');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../..');
const dest = path.join(root, 'docs/screenshots');
fs.mkdirSync(dest, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  try {
    for (const lang of ['ja', 'en']) {
      const page = await browser.newPage({
        viewport: { width: 1280, height: 860 }, deviceScaleFactor: 1.5,
        colorScheme: 'light', locale: lang,
      });
      await page.goto(pathToFileURL(path.join(root, 'preview/index.html')).href);
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.locator('html').getAttribute('lang'), lang);
      assert.equal(await page.locator('#error').isVisible(), false);
      const hero = await page.locator('.hero').boundingBox();
      assert.ok(hero);
      await page.screenshot({ clip: { x: 0, y: 0, width: 1280, height: Math.ceil(hero.y + hero.height) },
        path: path.join(dest, 'preview-' + lang + '.png') });
      if (lang === 'ja') {
        await page.locator('#read').screenshot({ path: path.join(dest, 'mixed-vertical.png') });
        await page.setViewportSize({ width: 390, height: 844 });
        await page.locator('#theme').click();
        await page.evaluate(() => scrollTo(0, 0));
        await page.screenshot({ path: path.join(dest, 'phone-dark.png') });
      }
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
