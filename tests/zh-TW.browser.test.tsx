// Copied into apps/web/src/components in the disposable v0.1.18 test tree.
import type * as Context from "effect/Context";
import { getMessages, msg, ordinal, part, plural, select, T, Var } from "gt-react";
import { expect, it, vi } from "vite-plus/test";
import { page } from "vite-plus/test/browser";
import "~/index.css";
import * as primaryAuth from "~/environments/primary/auth";
import { getClientSettings } from "~/hooks/useSettings";
import { resolveWebLocaleSelection } from "~/i18n/locales";
import { startI18n, whenLocaleReady } from "~/i18n/runtime";
import { installFakeEnvironment, type FakeDriver } from "../../test/fakeEnvironment";
import { openApp } from "../../test/openApp";
import { render } from "../../test/render";

vi.mock("~/environments/primary/auth", { spy: true });
vi.mock("../../../../packages/client-runtime/src/connection/driver.ts", async (importOriginal) => {
  const [actual, { fakeDriver }, Layer] = await Promise.all([
    importOriginal<{ readonly ConnectionDriver: Context.Key<unknown, FakeDriver> }>(),
    import("../../test/fakeEnvironment"),
    import("effect/Layer"),
  ]);
  return { ...actual, layer: Layer.succeed(actual.ConnectionDriver, fakeDriver) };
});

it("recognizes the Windows Taiwan UI language without overriding other regions or choices", () => {
  for (const tag of ["zh-Hant-TW", "zh_Hant_TW", "zh-Hant-TW-u-nu-latn"]) {
    expect(resolveWebLocaleSelection("system", ["en-US"], [tag]).catalogLocale).toBe("zh-TW");
    expect(resolveWebLocaleSelection("system", [tag]).catalogLocale).toBe("zh-TW");
  }
  for (const tag of ["zh-Hant", "zh-Hant-HK", "zh-Hant-MO", "zh-MO"]) {
    expect(resolveWebLocaleSelection("system", [tag, "ja-JP"]).catalogLocale).toBe("ja");
  }
  expect(resolveWebLocaleSelection("system", [], ["en-US", "zh-Hant-TW"]).catalogLocale).toBe("en");
  expect(resolveWebLocaleSelection("zh", [], ["zh-Hant-TW"]).catalogLocale).toBe("zh");
});

it("selects Taiwan only for matching system languages or an explicit choice", () => {
  for (const tag of ["zh-TW", "zh_TW", "zh-TW-u-nu-latn"]) {
    expect(resolveWebLocaleSelection("system", ["en-US"], [tag]).catalogLocale).toBe("zh-TW");
  }
  expect(resolveWebLocaleSelection("system", ["zh-CN"]).catalogLocale).toBe("zh");
  expect(resolveWebLocaleSelection("system", ["zh-HK", "en-US"]).catalogLocale).toBe("en");
  expect(resolveWebLocaleSelection("zh-TW", ["zh-CN"]).catalogLocale).toBe("zh-TW");
});

it("switches the General settings UI between English, Taiwan Chinese and Simplified Chinese", async () => {
  using environment = installFakeEnvironment([]);
  using auth = vi.spyOn(primaryAuth, "resolveInitialServerAuthGateState")
    .mockResolvedValue({ status: "authenticated" });
  await page.viewport(1360, 920);
  await using app = await openApp("/settings/general");
  startI18n();
  await whenLocaleReady();

  async function choose(label: string, option: string, expected: string) {
    await app.getByRole("combobox", { name: label, exact: true }).click();
    await page.getByRole("option", { name: option, exact: true }).click();
    await vi.waitFor(() => expect(getClientSettings().language).toBe(expected));
    await whenLocaleReady();
  }

  await choose("Language", "繁體中文（台灣）", "zh-TW");
  await expect.element(app.getByRole("combobox", { name: "語言", exact: true }))
    .toHaveTextContent("繁體中文（台灣）");
  await expect.element(app.getByText("時間格式", { exact: true })).toBeVisible();
  await expect.element(app.getByText("選擇「系統預設」會沿用瀏覽器或作業系統的語言。")).toBeVisible();
  const resolve = await getMessages();
  expect(resolve(msg("Voice settings"))).toBe("語音設定");
  expect(resolve(msg("Unlisted Taiwan fallback probe"))).toBe("Unlisted Taiwan fallback probe");
  await page.screenshot({ path: "taiwan-settings.png" });

  await choose("語言", "中文（简体）", "zh");
  await expect.element(app.getByText("系统默认跟随浏览器或操作系统的语言。")).toBeVisible();
  await choose("语言", "English", "en");
  await expect.element(app.getByText("System default follows your browser or OS language.")).toBeVisible();
}, 45_000);

it("renders translated branches, ordinals and inline components with the Web GT runtime", async () => {
  await using screen = await render(
    <p><T>Stop <Var>{2}</Var> of <Var>{7}</Var></T></p>,
    { locale: "zh-TW", router: false },
  );
  await expect.element(screen.getByText("第 2 站，共 7 站")).toBeVisible();
  const m = await getMessages();
  for (const count of [1, 3, 12]) {
    expect(m(msg`${plural({ count }, {
      one: part`Delete ${{ count }} thread?`,
      other: part`Delete ${{ count }} threads?`,
    })}`)).toBe(`要刪除 ${count} 個對話串嗎？`);
    expect(m(msg`${ordinal({ count }, {
      one: part`${{ count }}st try`,
      two: part`${{ count }}nd try`,
      few: part`${{ count }}rd try`,
      other: part`${{ count }}th try`,
    })}`)).toBe(`第 ${count} 次嘗試`);
  }
  for (const [term, label] of [["cr", "變更要求"], ["mr", "合併要求"], ["pr", "Pull Request"]] as const) {
    expect(m(msg`${select({ term }, {
      mr: "Merge request", cr: "Change request", other: "Pull request",
    })} #${{ number: 123 }} files`)).toBe(`${label} #123 的檔案`);
  }
});
