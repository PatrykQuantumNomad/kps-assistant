import { fileURLToPath } from "node:url";
import { mergeConfig, defineConfig } from "vitest/config";
import viteConfig from "./vite.config";
import tsconfigPaths from 'vite-tsconfig-paths';

export default mergeConfig(
    viteConfig,
    defineConfig({
      plugins: [tsconfigPaths()],
      test: {
        globals: true,
        environment: "node",
        root: fileURLToPath(new URL("./", import.meta.url)),
        reporters: ['basic'],
        coverage: {
          provider: "v8",
          reporter: ['text', 'json', ['html', { subdir: 'html'}]],
          enabled: true,
          
        },
      },
    }),
  );