// Verify the freeze-frame gesture on a phone-sized viewport.
// Usage: node tools/shoot.mjs <page.html> <outdir>
import { chromium } from "playwright-core";

const page_path = process.argv[2];
const out = process.argv[3];

const browser = await chromium.launch({
  executablePath: "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
  args: ["--no-sandbox", "--autoplay-policy=no-user-gesture-required"],
});

const ctx = await browser.newContext({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 3,
  hasTouch: true,
  isMobile: true,
});

const page = await ctx.newPage();
const problems = [];
page.on("console", (m) => m.type() === "error" && problems.push(m.text()));
page.on("pageerror", (e) => problems.push(String(e)));

await page.goto(`file://${page_path}`);
await page.waitForTimeout(1800);

const plate = page.locator(".plate").first();
await page.screenshot({ path: `${out}/d-playing.png` });

// Report what the video element is actually doing before we touch it.
const before = await page.evaluate(() => {
  const v = document.querySelector("video");
  return { paused: v.paused, t: +v.currentTime.toFixed(2), w: v.videoWidth, h: v.videoHeight };
});

// Tap low-left, over the cheek — the push-in should favour that point.
const box = await plate.boundingBox();
await page.touchscreen.tap(box.x + box.width * 0.34, box.y + box.height * 0.62);
await page.waitForTimeout(1200);
await page.screenshot({ path: `${out}/d-held.png` });

const after = await page.evaluate(() => {
  const v = document.querySelector("video");
  const p = document.querySelector(".plate");
  return {
    paused: v.paused,
    t: +v.currentTime.toFixed(2),
    held: p.classList.contains("held"),
    ox: p.style.getPropertyValue("--ox"),
    oy: p.style.getPropertyValue("--oy"),
    tc: document.querySelector(".tc").textContent,
    plateH: Math.round(p.getBoundingClientRect().height),
  };
});

console.log("before tap:", JSON.stringify(before));
console.log("after  tap:", JSON.stringify(after));
console.log("console errors:", problems.length ? problems : "none");

await browser.close();
