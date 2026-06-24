const fs = require("node:fs");
const path = require("node:path");

const outputDir = path.resolve(__dirname, "../../../outputs/rice-dashboard");
const preserved = new Set(["data", "_headers", "README.md"]);

if (!fs.existsSync(outputDir)) {
  fs.mkdirSync(outputDir, { recursive: true });
}

for (const entry of fs.readdirSync(outputDir, { withFileTypes: true })) {
  if (preserved.has(entry.name)) continue;

  const target = path.join(outputDir, entry.name);
  fs.rmSync(target, { recursive: true, force: true });
}
