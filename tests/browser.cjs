// Optional local browser smoke test. Requires playwright and Chromium.
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
const {chromium} = require("playwright");
const {simulate} = require("../site/app.js");

(async () => {
  assert.equal(simulate(100, 60, 0, 0), 40);
  assert.equal(simulate(100, 60, 25, 20), 35);
  const browser = await chromium.launch({executablePath:process.env.RETAIL_CHROMIUM || undefined});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.goto(pathToFileURL(path.resolve(__dirname,"../site/index.html")).href);
    assert.equal(await page.locator("#kpis article").count(), 3);
    assert.match(await page.locator("#kpis").innerText(), /48,786/);
    assert.equal(await page.locator("#monthly tbody tr").count(), 36);
    await page.selectOption("#channel", "Online");
    await page.selectOption("#period", "2025");
    assert.equal(await page.locator("#monthly tbody tr").count(), 12);
    assert.doesNotMatch(await page.locator("#kpis").innerText(), /48,786/);
    const before = await page.locator("#scenario").innerText();
    await page.locator("#volume").focus();
    await page.keyboard.press("End");
    assert.notEqual(await page.locator("#scenario").innerText(), before);
    assert.equal(await page.locator("#segments tbody tr").count(), 4);
    assert.equal(await page.locator("#alerts tbody tr").count(), 25);
    const download = page.waitForEvent("download");
    await page.getByText("Download daily forecast and bounds").click();
    assert.equal((await download).suggestedFilename(), "forecast.csv");
    await page.setViewportSize({width:375,height:812});
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    assert.deepEqual(errors, []);
    console.log("Browser smoke test passed");
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode = 1;});
