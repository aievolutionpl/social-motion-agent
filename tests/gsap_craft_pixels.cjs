const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
const crypto = require("node:crypto");

(async () => {
  const browser = await chromium.launch({headless:true,
    ...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH ? {executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH} : {})});
  try {
    const page = await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.goto(pathToFileURL(process.argv[2]).href);
    await page.waitForFunction(() => window.motionReady === true);
    await page.evaluate(() => document.fonts.ready);
    const frame = async t => {
      await page.evaluate(t => window.seek(t), t);
      return crypto.createHash("sha256").update(await page.screenshot()).digest("hex");
    };
    const times = [0.35, 1.25, 2.45, 4.5, 6.8];
    const hashes = {};
    for (const t of times) hashes[t] = await frame(t);
    assert.equal(new Set(Object.values(hashes)).size, times.length, "each sampled beat must visibly change");
    for (const t of [6.8, 0.35, 4.5, 1.25, 2.45, 0.35]) {
      assert.equal(await frame(t), hashes[t], "nonmonotonic seek must be deterministic at " + t);
    }
    const before = await page.evaluate(() => {window.seek(2);return document.querySelector("#shape").getAttribute("d");});
    const after = await page.evaluate(() => {window.seek(4.5);return document.querySelector("#shape").getAttribute("d");});
    assert.notEqual(before, after, "MorphSVG must actually change the path");
    const draw = await page.evaluate(() => {
      window.seek(1.6);const a=getComputedStyle(document.querySelector("#trace")).strokeDasharray;
      window.seek(2.6);const b=getComputedStyle(document.querySelector("#trace")).strokeDasharray;
      return [a,b];
    });
    assert.notEqual(draw[0], draw[1], "DrawSVG must actually animate the stroke");
    assert.ok(await page.locator(".motion-word").count() >= 3, "SplitText must actually split the headline");
    assert.deepEqual(errors, []);
    console.log("GSAP plugins, changing pixels, and out-of-order seeking verified");
  } finally { await browser.close(); }
})().catch(err => {console.error(err);process.exit(1);});
