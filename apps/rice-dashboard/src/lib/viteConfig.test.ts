import assert from "node:assert/strict";
import path from "node:path";
import test from "node:test";
import { isSafeOutputDataPath } from "../../vite.config";

const outputDataDir = path.resolve("/repo/outputs/rice-dashboard/data");

test("isSafeOutputDataPath allows files inside output data directory", () => {
  const filePath = path.resolve(outputDataDir, "items.json");

  assert.equal(isSafeOutputDataPath(outputDataDir, filePath), true);
});

test("isSafeOutputDataPath rejects sibling paths that only share the same prefix", () => {
  const filePath = path.resolve(outputDataDir, "../data-secret/leak.json");

  assert.equal(isSafeOutputDataPath(outputDataDir, filePath), false);
});

test("isSafeOutputDataPath rejects paths outside output data directory", () => {
  const filePath = path.resolve(outputDataDir, "../../secret.json");

  assert.equal(isSafeOutputDataPath(outputDataDir, filePath), false);
});
