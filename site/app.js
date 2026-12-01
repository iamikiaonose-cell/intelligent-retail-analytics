"use strict";
const byId = id => document.getElementById(id);
const money = new Intl.NumberFormat("en-US", {style:"currency", currency:"USD", maximumFractionDigits:0});
const dollars = value => money.format(value);
const number = value => value.toLocaleString("en-US");

function summarize(rows, channel, period) {
  return rows.filter(row => (channel === "All" || channel === row.channel) &&
    (period === "All" || row.day.startsWith(period))).reduce((result, row) => {
    result.revenue += row.revenue_cents / 100;
    result.cost += row.cost_cents / 100;
    result.orders += row.orders;
    const month = row.day.slice(0, 7);
    result.months[month] = (result.months[month] || 0) + row.revenue_cents / 100;
    return result;
  }, {revenue:0, cost:0, orders:0, months:{}});
}

function simulate(revenue, cost, volumePercent, costPercent) {
  const volume = 1 + volumePercent / 100;
  return revenue * volume - cost * volume * (1 + costPercent / 100);
}

function table(id, headers, rows) {
  const element = document.createElement("table");
  const top = element.createTHead().insertRow();
  headers.forEach(label => {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = label;
    top.append(cell);
  });
  const body = element.createTBody();
  rows.forEach(row => {
    const line = body.insertRow();
    row.forEach(value => { line.insertCell().textContent = value; });
  });
  byId(id).replaceChildren(element);
}

function chart(id, values, first, last) {
  const canvas = byId(id);
  const ctx = canvas.getContext("2d");
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.scale(ratio, ratio);
  const max = Math.max(1, ...values) * 1.12;
  const bottom = height - 25;
  const x = i => 8 + (width - 16) * i / Math.max(1, values.length - 1);
  const y = value => bottom - (bottom - 22) * value / max;
  ctx.font = "12px system-ui";
  ctx.fillStyle = "#b8c9be";
  ctx.fillText(dollars(max), 8, 15);
  ctx.fillText(first, 8, height - 6);
  ctx.fillText(last, width - 8 - ctx.measureText(last).width, height - 6);
  ctx.strokeStyle = "#354c40";
  ctx.beginPath();
  ctx.moveTo(8, bottom);
  ctx.lineTo(width - 8, bottom);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x(0), y(values[0]));
  values.slice(1).forEach((value, i) => ctx.lineTo(x(i + 1), y(value)));
  ctx.strokeStyle = "#c5f581";
  ctx.lineWidth = 2.5;
  ctx.stroke();
}

function initialize(data) {
  const {metrics, daily, forecast, segments, alerts} = data;
  byId("status").hidden = true;
  const total = forecast.reduce((sum, row) => sum + row.estimate, 0);
  byId("forecast-note").textContent = dollars(total) + " across all channels. " +
    metrics.selected + " selected by rolling backtests.";
  byId("alert-note").textContent = metrics.alert_count + " flags in the final 90 days. " +
    "Showing up to 25 of the highest-scoring alerts across all channels.";
  table("segments", ["Segment", "Customers", "Recency", "Orders", "Spend"], segments.map(row =>
    [row.segment + 1, row.customers, row.recency + " days", row.orders, dollars(row.spend_cents / 100)]));
  table("alerts", ["Order", "Date", "Channel", "Units", "Discount", "Net revenue"], alerts.map(row =>
    [row.id, row.day.slice(0,10), row.channel, row.units, row.discount + "%", dollars(row.revenue_cents / 100)]));
  const render = () => {
    const totals = summarize(daily, byId("channel").value, byId("period").value);
    byId("kpis").replaceChildren(...[["Net revenue", dollars(totals.revenue)],
      ["Gross profit", dollars(totals.revenue - totals.cost)], ["Orders", number(totals.orders)]].map(([label, value]) => {
      const item = document.createElement("article");
      const strong = document.createElement("strong");
      strong.className = "kpi";
      strong.textContent = value;
      item.append(strong, label);
      return item;
    }));
    const months = Object.entries(totals.months).sort(([a], [b]) => a.localeCompare(b));
    table("monthly", ["Month", "Net revenue"], months.map(([month, value]) => [month, dollars(value)]));
    chart("sales", months.map(([, value]) => value), months[0][0], months.at(-1)[0]);
    chart("forecast", forecast.map(row => row.estimate), forecast[0].day, forecast.at(-1).day);
    updateScenario(totals);
  };
  function updateScenario({revenue, cost}) {
    const volume = Number(byId("volume").value);
    const unitCost = Number(byId("cost").value);
    byId("volume-value").value = volume + "%";
    byId("cost-value").value = unitCost + "%";
    const profit = simulate(revenue, cost, volume, unitCost);
    byId("scenario").textContent = dollars(profit) + " gross profit · " +
      dollars(profit - (revenue - cost)) + " change from baseline";
  }
  ["channel","period"].forEach(id => byId(id).addEventListener("change", render));
  ["volume","cost"].forEach(id => byId(id).addEventListener("input", () =>
    updateScenario(summarize(daily, byId("channel").value, byId("period").value))));
  window.addEventListener("resize", render);
  render();
}

if (typeof module !== "undefined") module.exports = {summarize, simulate};
if (typeof window !== "undefined") {
  if (window.retail) initialize(window.retail);
  else byId("status").textContent = "Dashboard data is missing. Run python retail.py from the project folder.";
}
