const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const {summarize, simulate} = require("../site/app.js");

const context = {window:{}};
vm.runInNewContext(fs.readFileSync(path.resolve(__dirname, "../outputs/dashboard.js"), "utf8"), context);
const {daily, metrics} = context.window.retail;

test("unfiltered and filtered dashboard totals reconcile", () => {
  const all = summarize(daily, "All", "All");
  assert.equal(all.orders, metrics.orders);
  assert.ok(Math.abs(all.revenue - metrics.revenue) < .0001);
  assert.ok(Math.abs(all.revenue - all.cost - metrics.gross_profit) < .0001);
  const online = summarize(daily, "Online", "2025");
  const selected = daily.filter(row => row.channel === "Online" && row.day.startsWith("2025"));
  assert.equal(online.orders, selected.reduce((sum,row) => sum + row.orders, 0));
  assert.equal(Object.keys(online.months).length, 12);
});

test("simulation reproduces base case and scales volume and unit cost", () => {
  assert.equal(simulate(100, 60, 0, 0), 40);
  assert.equal(simulate(100, 60, 25, 20), 35);
  assert.equal(simulate(100, 60, -25, 0), 30);
});
