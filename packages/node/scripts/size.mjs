import { readdirSync, readFileSync } from "node:fs";
import { gzipSync } from "node:zlib";

let raw = 0;
let gz = 0;
let coreGz = 0;
let mapGz = 0;
for (const f of readdirSync("dist/esm").filter((n) => n.endsWith(".js"))) {
  const buf = readFileSync(`dist/esm/${f}`);
  const fileGz = gzipSync(buf, { level: 9 }).length;
  raw += buf.length;
  gz += fileGz;
  if (f.startsWith("map")) mapGz += fileGz;
  else coreGz += fileGz;
}
console.log(
  `ESM total: ${(raw / 1024).toFixed(1)} KB raw, ${(gz / 1024).toFixed(1)} KB gzip ` +
  `(core: ${(coreGz / 1024).toFixed(1)} KB, maps: ${(mapGz / 1024).toFixed(1)} KB)`,
);
if (gz > 135 * 1024) {
  console.error("over the 135 KB gzip budget");
  process.exit(1);
}
