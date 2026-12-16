import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const output = fileURLToPath(new URL("../static/kds/", import.meta.url));
const check = process.argv.includes("--check");
const pkg = "@blandskron/design-system";
const core = import.meta.resolve(pkg + "/core.css");
const dist = (file) => readFileSync(new URL(import.meta.resolve(pkg + "/" + file)));
const files = new Map([
  ["kronplan.css", Buffer.concat([dist("core.css"), Buffer.from("\n"), dist("brands/kronplan.css")])],
  ["LICENSE", readFileSync(new URL("../LICENSE", core))],
  ["THIRD_PARTY_NOTICES.md", readFileSync(new URL("../THIRD_PARTY_NOTICES.md", core))],
]);
for (const font of ["inter", "jetbrains-mono"]) {
  for (const extension of ["woff2", "LICENSE"]) {
    const path = `assets/${font}.${extension}`;
    files.set(path, dist(path));
  }
}

const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");
if (existsSync(output)) {
  for (const path of readdirSync(output, { recursive: true })) {
    const name = path.replaceAll("\\", "/");
    if (name !== "assets" && !files.has(name)) {
      throw new Error(`Archivo inesperado en static/kds: ${name}. Revisar antes de sincronizar.`);
    }
  }
}

for (const [name, bytes] of files) {
  const path = join(output, name);
  if (!check) {
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, bytes);
  }
  const expected = hash(bytes);
  if (!existsSync(path) || hash(readFileSync(path)) !== expected) {
    throw new Error(`Diferencia en static/kds/${name}. Ejecuta npm run kds:sync y revisa el diff.`);
  }
  console.log(expected, name);
}
