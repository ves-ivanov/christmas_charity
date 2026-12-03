// Render every SVG in bazaar/images/ to PNG (2x) in bazaar/images/png/ for slides/print.
// Run: node bazaar/images/src/render_png.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = path.resolve(__dirname, '..');
  const out = path.join(dir, 'png');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const scale = Number(process.env.SCALE || 2);
  const page = await browser.newPage({ deviceScaleFactor: scale });
  for (const f of fs.readdirSync(dir).filter((n) => n.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    const el = await page.$('svg');
    await el.screenshot({ path: path.join(out, f.replace(/\.svg$/, '.png')) });
    console.log('png', f);
  }
  await browser.close();
})();

// Printable 2-page A4 PDF of the true-scale templates.
(async () => {
  const dir = path.resolve(__dirname, '..');
  const pages = ['templates-page1.svg', 'templates-page2.svg']
    .map((f) => `<div style="page-break-after:always">${fs.readFileSync(path.join(dir, f), 'utf8')}</div>`)
    .join('');
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(`<html><head><style>@page{size:A4;margin:0}body{margin:0}svg{display:block}</style></head><body>${pages}</body></html>`);
  await page.pdf({ path: path.join(dir, 'templates-A4-print.pdf'), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  console.log('pdf templates-A4-print.pdf');
  await browser.close();
})();
