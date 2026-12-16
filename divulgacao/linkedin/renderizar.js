// Renderiza carrossel.html em lamina_NN.png (1080x1350) e carrossel_linkedin.pdf.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname;
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.join(dir, 'carrossel.html'));
  await pg.waitForTimeout(300);
  const els = await pg.$$('section.slide');
  for (let i = 0; i < els.length; i++) {
    await els[i].screenshot({ path: path.join(dir, `lamina_${String(i + 1).padStart(2, '0')}.png`) });
  }
  await pg.pdf({ path: path.join(dir, 'carrossel_linkedin.pdf'), width: '1080px', height: '1350px', printBackground: true });
  await nav.close();
  console.log(`${els.length} lâminas renderizadas`);
})();
