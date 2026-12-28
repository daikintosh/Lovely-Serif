// Product regression tests. Run npm test after generating the preview.
'use strict';
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { chromium, webkit } = require('playwright');
const { pathToFileURL } = require('node:url');
const http = require('node:http');
const path = require('node:path');
const fs = require('node:fs');

const root = path.resolve(__dirname, '../..');
const standalone = process.env.SPECIMEN || path.join(root, 'tmp/LovelySerif-Specimen.html');
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
// A narrow allowlist keeps .git, source data and the local environment private.
const server = http.createServer((request, response) => {
  const file = new URL(request.url, 'http://localhost').pathname;
  if (!/^\/(preview\/index\.html|examples\/html\/index\.html|fonts\/(LovelySerif-Regular(-std)?\.woff2|lovely-serif\.css)|reports\/compare\/[a-zA-Z0-9]+\.svg)$/.test(file)) {
    response.writeHead(404).end(); return;
  }
  response.writeHead(200, { 'Content-Type': types[path.extname(file)] });
  response.end(fs.readFileSync(path.join(root, file)));
});

async function testMissingStd(browser, base) {
  const page = await browser.newPage({ locale: 'ja', serviceWorkers: 'block' });
  try {
    page.setDefaultTimeout(8000);
    const problems = [];
    page.on('pageerror', err => problems.push(err.message.slice(0, 180)));
    await page.route('**/*', route => {
      const url = route.request().url();
      if (url === base + '/fonts/LovelySerif-Regular-std.woff2') return route.fulfill({ status: 404 });
      if (url.startsWith(base + '/') || url.startsWith('data:')) return route.continue();
      problems.push('unexpected request: ' + url.slice(0, 90));
      return route.abort();
    });
    await page.goto(base + '/preview/index.html');
    const input = page.locator('#sheet');
    await input.fill('読みやすい。 Readability');
    await page.locator('#font').selectOption('1');
    await page.locator('#error').waitFor({ state: 'visible' });
    assert.match(await page.locator('#coverage').textContent(), /代替書体/);
    await page.locator('#language').click();
    assert.match(await page.locator('#coverage').textContent(), /fallback font/);
    await page.locator('#font').selectOption('0');
    assert.equal(await page.locator('#error').isVisible(), false);
    assert.match(await page.locator('#coverage').textContent(), /All characters/);
    assert.equal(await input.inputValue(), '読みやすい。 Readability');
    assert.deepEqual(problems, []);
  } finally { await page.close(); }
}

async function test(browser, base, target, width, language, dark) {
  const page = await browser.newPage({ viewport: { width, height: 820 }, locale: language,
    colorScheme: dark ? 'dark' : 'light', serviceWorkers: 'block' });
  try {
    page.setDefaultTimeout(8000);
    const problems = [];
    page.on('pageerror', err => problems.push(err.message.slice(0, 180)));
    page.on('console', msg => { if (msg.type() === 'error') problems.push(msg.text().slice(0, 180)); });
    page.on('requestfailed', req => problems.push(req.url().slice(0, 128)));
    await page.route('**/*', route => {
      const u = route.request().url();
      if (u.startsWith('data:') || (target.startsWith('file:') ? u.startsWith('file:') : u.startsWith(base + '/'))) {
        return route.continue();
      }
      problems.push('unexpected request: ' + u.slice(0, 90));
      return route.abort();
    });
    // Never write to the real system clipboard from the test runner.
    await page.addInitScript(allow => {
      Object.defineProperty(navigator, 'clipboard', { value: {
        writeText: async value => {
          if (!allow) throw new Error('unavailable');
          window.copiedExample = value;
        }
      }});
    }, dark);
    await page.goto(target, { waitUntil: 'load' });
    const overflow = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
      'overflow at ' + width + 'px in ' + target);
    const loaded = async family => {
      const state = await page.evaluate(async name => {
        await document.fonts.ready;
        const faces = await document.fonts.load('32px "' + name + '"', '雨かすTōkyō');
        return faces.map(f => f.status);
      }, family);
      assert.deepEqual(state, ['loaded'], family + ' should be downloaded');
    };
    await loaded('Lovely Serif');
    await overflow();
    if (target.includes('examples/html/')) {
      await loaded('Lovely Serif Std');
      assert.equal(await page.locator('.vertical').evaluate(el => getComputedStyle(el).writingMode), 'vertical-rl');
      assert.deepEqual(problems, []); return;
    }
    const csp = await page.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute('content');
    assert.doesNotMatch(csp, /unsafe-inline/);
    for (const tag of ['style', 'script']) {
      const hash = createHash('sha256').update(await page.locator(tag).textContent()).digest('base64');
      assert.ok(csp.includes(tag + "-src 'sha256-" + hash + "'"), tag + ' should match CSP');
    }
    if (target === pathToFileURL(standalone).href) {
      assert.match(csp, /font-src data:; img-src data:;/);
    }
    const lang = () => page.locator('html').getAttribute('lang');
    const theme = () => page.locator('html').getAttribute('data-theme');
    assert.equal(await lang(), language);
    assert.equal(await theme(), dark ? 'dark' : 'light');
    await page.locator('#next').click();
    assert.equal(await page.locator('#glyph').textContent(), '美');
    await page.locator('#prev').click();
    assert.equal(await page.locator('#glyph').textContent(), '永');
    await page.locator('#theme').click();
    assert.equal(await theme(), dark ? 'light' : 'dark');
    const input = page.locator('#sheet');
    await input.fill('がぱ 𠮟剝頰塡 Tōkyō Ōsaka ff ﬁ €');
    const warning = () => page.locator('#coverage').evaluate(e => e.classList.contains('warn'));
    assert.equal(await warning(), false);
    await page.locator('#font').selectOption('1');
    await loaded('Lovely Serif Std');
    assert.match(await input.evaluate(e => getComputedStyle(e).fontFamily), /Lovely Serif Std/);
    assert.equal(await warning(), false);
    const discretionary = 'type\u00adsetting';
    await input.fill(discretionary);
    assert.equal(await warning(), false, 'soft hyphen is a layout control');
    assert.equal(await input.inputValue(), discretionary);
    const decomposed = 'がぱ Tōkyō café'.normalize('NFD');
    await input.fill(decomposed);
    assert.equal(await warning(), false);
    assert.equal(await input.inputValue(), decomposed, 'coverage must not edit the input');
    await input.fill('q\u0301 \uF902'); // Keep uncomposable accents and CJK variants distinct.
    assert.match(await page.locator('#coverage').textContent(), /U\+0301.*\uF902/);
    await input.fill('ゑヱヹ㋽🚀 <img src=x onerror=alert(1)>');
    assert.equal(await warning(), true);
    assert.match(await page.locator('#coverage').textContent(), /ゑ.*ヱ.*ヹ.*㋽.*🚀/);
    assert.equal(await page.locator('img[src=x]').count(), 0);
    await page.locator('#language').click();
    assert.equal(await lang(), language === 'ja' ? 'en' : 'ja');
    assert.match(await input.inputValue(), /ゑヱヹ㋽/);
    await overflow();
    for (const key of ['ja', 'en', 'mixed', 'figures']) {
      await page.locator('[data-sample="' + key + '"]').click();
      assert.equal(await warning(), false, 'unsupported sample ' + key);
    }
    const spacing = () => input.evaluate(e => e.style.fontFeatureSettings);
    assert.match(await spacing(), /"chws"(?! 0)/);
    await page.locator('#vertical').click();
    assert.match(await spacing(), /"vchw"(?! 0)/);
    for (const id of ['palt', 'kern', 'liga']) await page.locator('#' + id).click();
    assert.match(await spacing(), /"vchw" 0/);
    assert.equal(await input.evaluate(e => getComputedStyle(e).writingMode), 'vertical-rl');
    assert.match(await input.evaluate(e => e.style.fontFeatureSettings), /vpal/);
    for (const id of ['size', 'tracking', 'leading']) await page.locator('#' + id).press('End');
    assert.equal(await input.evaluate(e => getComputedStyle(e).fontSize), '128px');
    await overflow();
    await page.locator('#reset').click();
    assert.equal(await input.evaluate(e => getComputedStyle(e).writingMode), 'horizontal-tb');
    assert.equal(await page.locator('#font').inputValue(), '0');
    assert.equal(await input.evaluate(e => e.value === e.defaultValue), true);
    assert.equal(await page.locator('#liga').isChecked(), true);
    // Lazy comparison art sits above the code. Loading it must not move the target.
    const codeTop = () => page.locator('#copy').evaluate(e => e.getBoundingClientRect().top + scrollY);
    const before = await codeTop();
    await page.locator('#copy').scrollIntoViewIfNeeded();
    await page.evaluate(() => Promise.all(Array.from(document.images, img => {
      img.loading = 'eager';
      return img.decode();
    })));
    assert.ok(Math.abs(await codeTop() - before) <= 1, 'specimen shifted while loading the artwork');
    await page.locator('#copy').click();
    await page.waitForFunction(() => document.querySelector('#copied').textContent.length > 0);
    assert.equal(await page.evaluate(allowed =>
      (allowed ? window.copiedExample : String(getSelection())) === document.querySelector('#snippet').textContent, dark), true);
    await page.locator('#letters summary').click();
    await page.locator('#use summary').click();
    await overflow();
    assert.equal(await page.locator('#error').isVisible(), false);
    assert.equal(await page.locator('.art img').count(), 6);
    assert.deepEqual(problems, []);
    if (width === 320) await testMissingStd(browser, base);
  } finally { await page.close(); }
}

(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port;
  let failed = 0, count = 0;
  try {
    for (const engine of [chromium, webkit]) {
      const browser = await engine.launch();
      try {
        for (const [target, width, lang, dark] of [
          ...[320, 375, 390, 735, 768, 1024, 1440].map((width, i) =>
            [base + '/preview/index.html', width, i % 2 ? 'en' : 'ja', i % 2 === 0]),
          [pathToFileURL(standalone).href, 390, 'en', false],
          [pathToFileURL(standalone).href, 1280, 'ja', true],
          [base + '/examples/html/index.html', 390, 'ja', false],
          ...(process.env.WEB_PREVIEW ? [[pathToFileURL(process.env.WEB_PREVIEW).href, 1280, 'en', false]] : []),
        ]) {
          const label = [engine.name(), width, lang, dark ? 'dark' : 'light', path.basename(target)].join(' ');
          try {
            count++; await test(browser, base, target, width, lang, dark); console.log('PASS', label);
          } catch (e) { failed++; console.error('FAIL', label, String(e.stack).slice(0, 700)); }
        }
      } finally { await browser.close(); }
    }
  } finally { server.close(); }
  console.log(count - failed + '/' + count + ' passed');
  if (failed) process.exitCode = 1;
})().catch(e => { console.error(e); process.exitCode = 1; });
