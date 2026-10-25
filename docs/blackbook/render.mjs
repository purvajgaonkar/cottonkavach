// Render helpers for the blackbook (needs playwright-core and Google Chrome).
//   node render.mjs pdf  <page.html> <out.pdf>
//   node render.mjs shots <preview.html> <out dir>      (one PNG per diagram)
// PLAYWRIGHT_CORE may point to playwright-core's index.mjs if it is not installed here.
import { pathToFileURL } from "url";

const lib = process.env.PLAYWRIGHT_CORE ? pathToFileURL(process.env.PLAYWRIGHT_CORE).href : "playwright-core";
const { chromium } = await import(lib);
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const [mode, input, output] = process.argv.slice(2);

const browser = await chromium.launch({ executablePath: CHROME });
const page = await browser.newPage({ deviceScaleFactor: mode === "shots" ? Number(process.env.SHOT_SCALE || 1.6) : 1 });
await page.goto(pathToFileURL(input).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);

if (mode === "pdf") {
  await page.pdf({ path: output, preferCSSPageSize: true, printBackground: true, tagged: true, outline: true });
} else {
  await page.setViewportSize({ width: 700, height: 900 });
  const names = await page.$$eval("h3", hs => hs.map(h => h.textContent));
  const divs = await page.$$("div.d");
  for (let i = 0; i < divs.length; i++) await divs[i].screenshot({ path: `${output}/${names[i]}.png` });
}
await browser.close();
