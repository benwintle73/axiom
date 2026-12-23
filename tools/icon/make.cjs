// node tools/icon/make.cjs : draws assets/icon-*.png from icon.svg
const { chromium } = require('playwright'), fs = require('fs'), p = require('path');
(async () => { const b = await chromium.launch(), svg = fs.readFileSync(p.join(__dirname, 'icon.svg'), 'utf8'); for (const s of [180, 192, 512]) { const g = await b.newPage({ viewport: { width: s, height: s } }); await g.setContent(`<style>*{margin:0}svg{display:block;width:${s}px;height:${s}px}</style>${svg}`); await g.screenshot({ path: p.join(__dirname, `../../assets/icon-${s}.png`) }); await g.close(); } await b.close(); })();
