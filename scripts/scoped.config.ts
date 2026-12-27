// This file runs next to the release's vite.config.ts in the isolated Web copy.
import type { ConfigEnv, Plugin, UserConfig } from "vite-plus";
import upstream from "./vite.config";

export default async (env: ConfigEnv) => {
  const config: UserConfig = await upstream(env);
  // The unpacked archive has no .git boundary. Avoid following pnpm links while
  // scanning for CSS classes. Keep the upstream @source for terminal-ghostty.
  const scopeStyles: Plugin = {
    name: "t3code-zh-tw:scope-styles",
    enforce: "pre",
    transform(code, id) {
      if (id !== import.meta.dirname + "/src/index.css") return;
      const marker = '@import "tailwindcss";';
      if (!code.includes(marker)) this.error("找不到 Tailwind 入口");
      return code.replace(marker, [
        '@import "tailwindcss" source("./");',
        '@source "../index.html";',
        '@source "../epub-preview.html";',
      ].join("\n"));
    },
  };
  return { ...config, plugins: [scopeStyles, ...(config.plugins ?? [])] };
};
