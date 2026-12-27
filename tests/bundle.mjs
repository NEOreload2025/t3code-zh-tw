// Exercise the production bundle in an ephemeral browser. All requests are local fixtures.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { existsSync, readFileSync } from "node:fs";
import { resolve, sep } from "node:path";

const build = process.env.T3_TW_BUILD ?? "v0-1-18";
assert.match(build, /^[a-zA-Z0-9][a-zA-Z0-9_-]*$/);
const web = resolve(".work", build, "apps/web");
const { chromium } = createRequire(resolve(web, "package.json"))("playwright");
const current = process.argv.includes("--current") ||
  (!process.env.T3_TW_BUILD && !process.argv.includes("--phase1"));
const dist = current ? resolve(".work/phase2b/current") : resolve(web, "dist");
const manifest = JSON.parse(readFileSync(resolve(dist, ".vite/manifest.json"), "utf8"));
const original = process.argv.includes("--phase1");
const catalog = JSON.parse(readFileSync(original ? "locales/phase1/zh-TW.json" : "locales/zh-TW.json", "utf8"));
assert.equal(Object.keys(catalog).length, original ? 694 : 11905);
const asset = manifest["src/i18n/translations/zh-TW.json"].file;
// The project's own hosted-static branch needs no desktop bridge or live backend.
const origin = "https://app.t3.codes";
const browser = await chromium.launch();
try {
  const context = await browser.newContext({
    offline: true, serviceWorkers: "block", viewport: { width: 1360, height: 920 },
    locale: "zh-Hant-TW",
  });
  await context.routeWebSocket(/.*/, socket => socket.close());
  await context.route("**/*", async route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) return route.abort();
    const path = url.pathname === "/settings/general" ? "/index.html" : url.pathname;
    const file = resolve(dist, "." + path);
    if (!file.startsWith(dist + sep) || !existsSync(file)) return route.fulfill({ status: 404 });
    return route.fulfill({ path: file });
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const errors = [];
  page.on("pageerror", error => errors.push(error.message.slice(0, 180)));
  await page.addInitScript(() => {
    const key = "t3code:client-settings:v1";
    if (!localStorage.getItem(key)) {
      localStorage.setItem(key, JSON.stringify({
        language: "en", onboardingCompletedAt: "2026-01-01T00:00:00.000Z"
      }));
    }
  });
  const control = name => page.getByRole("combobox", { name, exact: true });
  const choose = async (from, option, to, selected = option) => {
    await control(from).click();
    await page.getByRole("option", { name: option, exact: true }).click();
    await control(to).waitFor();
    assert.equal((await control(to).innerText()).trim(), selected);
  };
  try {
    await page.goto(origin + "/settings/general", { waitUntil: "domcontentloaded" });
    if (!original) {
      await choose("Language", "System default", "語言", "系統預設");
      await choose("語言", "English", "Language");
    }
    await choose("Language", "繁體中文（台灣）", "語言");
    const loaded = await page.evaluate(async url => (await import(url)).default, "/" + asset);
    assert.deepEqual(loaded, catalog);
    console.log("Verified production translations:", Object.keys(loaded).length);
    await page.getByText("選擇「系統預設」會沿用瀏覽器或作業系統的語言。").waitFor();
    await page.reload({ waitUntil: "domcontentloaded" });
    await control("語言").scrollIntoViewIfNeeded();
    assert.equal((await control("語言").innerText()).trim(), "繁體中文（台灣）");
    await page.getByText("時間格式", { exact: true }).waitFor();
    await page.getByText("還原裝置預設值", { exact: true }).waitFor();
    assert.ok(await control("語言").evaluate(el => el.scrollWidth <= el.clientWidth));
    const screenshot = resolve(web, "taiwan-settings-bundle.png");
    if (!current && !existsSync(screenshot)) {
      await page.screenshot({ path: screenshot, animations: "disabled" });
    }
    await choose("語言", "中文（简体）", "语言");
    await choose("语言", "English", "Language");
    assert.deepEqual(errors, []);
    console.log(browser.version(), "en → zh-TW → reload → zh → en OK");
  } catch (error) {
    console.error((await page.locator("body").innerText()).slice(0, 900));
    throw error;
  }
} finally {
  await browser.close();
}
