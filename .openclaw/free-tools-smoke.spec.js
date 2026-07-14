const { test, expect } = require('@playwright/test');

const base = process.env.GOOSEKIT_SMOKE_BASE || 'http://127.0.0.1:8765';
const pages = ['/', '/tools/', '/all-tools/', '/json/', '/regex/', '/hash/', '/base64/', '/jwt/', '/diff/', '/url-encode/', '/curl-converter/', '/password/', '/qr-code/', '/image-compressor/', '/screenshot/', '/robots.txt', '/sitemap.xml'];

test.describe('Goosekit free tools reset smoke', () => {
  for (const path of pages) {
    test(`loads ${path}`, async ({ page }) => {
      const errors = [];
      page.on('console', msg => {
        if (msg.type() === 'error') errors.push(msg.text());
      });
      page.on('pageerror', err => errors.push(err.message));
      const response = await page.goto(`${base}${path}`, { waitUntil: 'domcontentloaded' });
      expect(response.status()).toBeLessThan(400);
      await page.waitForTimeout(300);
      expect(errors).toEqual([]);
    });
  }

  test('JSON formatter formats valid JSON', async ({ page }) => {
    await page.goto(`${base}/json/`, { waitUntil: 'domcontentloaded' });
    await page.fill('#input-area', '{"a":1}');
    await page.click('#btn-format');
    await expect(page.locator('#output-display')).toContainText('"a"');
  });

  test('QR generator renders a canvas', async ({ page }) => {
    await page.goto(`${base}/qr-code/`, { waitUntil: 'domcontentloaded' });
    await page.fill('#input-url', 'https://goosekit.dev');
    await page.click('#generate-btn');
    const size = await page.$eval('#qr-canvas', canvas => ({ width: canvas.width, height: canvas.height }));
    expect(size.width).toBeGreaterThan(0);
    expect(size.height).toBeGreaterThan(0);
  });
});
