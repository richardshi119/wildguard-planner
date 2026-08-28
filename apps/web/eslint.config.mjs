import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const requireFromEslint = createRequire(require.resolve("eslint/package.json"));
const { FlatCompat } = requireFromEslint("@eslint/eslintrc");

const compat = new FlatCompat({ baseDirectory: import.meta.dirname });
const config = [
  { ignores: [".next/**", "node_modules/**"] },
  ...compat.extends("next/core-web-vitals", "next/typescript"),
];

export default config;
