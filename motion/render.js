// Grava cenas da cena.html fotograma a fotograma (PNG com transparência).
// Uso: node render.js <jobs.json> [paralelo=3]   jobs: [{id,fmt,dur,ev,fps,out}]
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2])); const N = +(process.argv[3] || 3);
  const browser = await chromium.launch();
  const url = "file://" + path.join(__dirname, "cena.html");
  async function run(job) {
    const H = job.fmt === "h"; const page = await browser.newPage({ viewport: { width: H ? 1920 : 1080, height: H ? 1080 : 1920 } });
    await page.addInitScript(cfg => { window.__CFG = cfg; }, job);
    await page.goto(url); await page.waitForFunction(() => window.ready); await page.evaluate(() => document.fonts.ready);
    fs.mkdirSync(job.out, { recursive: true });
    const n = Math.round(job.dur * job.fps);
    const only = job.frames;  // opcional: só alguns frames (verificação)
    for (let f = 0; f < n; f++) {
      if (only && !only.includes(f)) continue;
      await page.evaluate(t => window.seek(t), f / job.fps);
      await page.screenshot({ path: path.join(job.out, `f${String(f).padStart(5, "0")}.png`), omitBackground: true });
    }
    await page.close(); console.log("ok", job.id, job.fmt, n);
  }
  const q = [...jobs]; await Promise.all(Array.from({ length: N }, async () => { while (q.length) await run(q.shift()); }));
  await browser.close();
})();
