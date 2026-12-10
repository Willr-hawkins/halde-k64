/*
  Copies the two web fonts from node_modules into static/fonts/, so they're
  served from our own domain (faster than Google Fonts, and no visitor data
  goes to Google). Latin only: everything on the site is in English.

  Run after changing a font version in package.json:
    npm install
    npm run vendor:fonts
*/

import { cpSync, mkdirSync, rmSync } from "node:fs";
import { join } from "node:path";

const target = "static/fonts";

// [file in node_modules, name in static/fonts]
const files = [
  // One variable file holds every weight (100–900) and width (62–125%)
  ["@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2", "archivo-latin.woff2"],
  ["@fontsource-variable/archivo/LICENSE", "LICENSE-archivo.txt"],
  ["@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2", "jetbrains-mono-latin-400.woff2"],
  ["@fontsource/jetbrains-mono/files/jetbrains-mono-latin-500-normal.woff2", "jetbrains-mono-latin-500.woff2"],
  ["@fontsource/jetbrains-mono/LICENSE", "LICENSE-jetbrains-mono.txt"],
];

rmSync(target, { recursive: true, force: true });
mkdirSync(target, { recursive: true });

for (const [from, to] of files) {
  cpSync(join("node_modules", from), join(target, to));
  console.log(`Copied ${to}`);
}