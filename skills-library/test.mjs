// Headless smoke test for the generated index.html.
//   npm i jsdom && node test.mjs
// Executes the real app JS in jsdom and exercises every view.
import { JSDOM } from "jsdom";
import fs from "node:fs";

const html = fs.readFileSync(new URL("./index.html", import.meta.url), "utf8");
let fail = 0;
const ok = (c, m) => { console.log((c ? "  ✓ " : "  ✗ ") + m); if (!c) fail++; };

const dom = new JSDOM(html, {
  url: "https://local.test/index.html",  // real URL so history.replaceState works in jsdom
  runScripts: "dangerously",
  pretendToBeVisual: true,               // provides requestAnimationFrame
  beforeParse(win) {
    win.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
  },
});

const { window } = dom;
const doc = window.document;
const App = window.App;
const $ = (s) => doc.querySelector(s);
const $$ = (s) => [...doc.querySelectorAll(s)];

console.log("App boot + stats");
ok(!!App, "App namespace exposed");
ok($$("#stats .stat").length === 4, "header shows 4 stat counters");

console.log("Collections view (default)");
ok($("#sidebar .sect-head"), "sidebar has a section header");
const collRows = $$("#sidebar > .node > .row");
ok(collRows.length >= 9, `at least 9 collection rows rendered (${collRows.length})`);

console.log("Expand a collection -> skills appear");
collRows[0].click();
ok($("#sidebar .kids .row"), "child skill rows appear after expand");
ok($("#detail .d-title"), "detail panel shows a title for the collection");

console.log("Select a skill -> full detail");
$("#sidebar .kids .row").click();
const title = $("#detail .d-title")?.textContent || "";
ok(title.length > 0, `skill detail title rendered: "${title.slice(0,40)}"`);
ok($$("#detail .panel h3").length >= 1, "skill detail has at least one panel");
ok(window.location.hash.startsWith("#s"), `URL hash deep-links the skill (${window.location.hash})`);

console.log("Search");
const q = $("#q");
q.value = "nursing";
q.dispatchEvent(new window.Event("input"));
await new Promise(r => setTimeout(r, 200));
ok(/matching skill/.test($("#sidebar .res-head")?.textContent || ""), "search shows results header");
ok($$("#sidebar .node .row").length > 0, "search returned skill rows");

console.log("Occupations view (SOC tree)");
App.setView("occupations");
const socRows = $$("#sidebar > .node > .row");
ok(socRows.length > 0, `SOC major groups rendered (${socRows.length})`);
ok($("#sidebar .code"), "occupation rows show monospace SOC codes");
socRows[0].click();
ok(/Detailed|Broad|Minor|Major group/.test($("#detail").textContent), "occupation detail shows level label");

console.log("Keywords view");
App.setView("keywords");
const kwTypeRows = $$("#sidebar > .node > .row");
ok(kwTypeRows.length >= 3, `keyword type groups rendered (${kwTypeRows.length})`);
kwTypeRows[0].click();
$("#sidebar .kids .row").click();
ok(/Skills tagged with this/.test($("#detail").textContent), "keyword detail lists tagged skills");

console.log("\n" + (fail ? `FAILED: ${fail} check(s)` : "ALL CHECKS PASSED"));
process.exit(fail ? 1 : 0);
