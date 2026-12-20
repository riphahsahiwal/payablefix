// ESLint 9 flat config for Next.js 15.
// eslint-config-next 15.5 exports legacy `{ extends }` objects (not flat
// arrays), so they are loaded through FlatCompat — the standard ESLint 9
// migration path. The ESM import of the subpaths also fails under pnpm +
// Node 24, so this file is CommonJS (require resolves them correctly).
const { defineConfig, globalIgnores } = require("eslint/config");
const { FlatCompat } = require("@eslint/eslintrc");

const compat = new FlatCompat({ baseDirectory: __dirname });

module.exports = defineConfig([
  ...compat.extends("next/core-web-vitals", "next/typescript"),
  // This config file itself must use require() (see header comment).
  {
    files: ["eslint.config.js"],
    rules: { "@typescript-eslint/no-require-imports": "off" },
  },
  globalIgnores([".next/", "node_modules/", "out/", "coverage/", "next-env.d.ts"]),
]);
