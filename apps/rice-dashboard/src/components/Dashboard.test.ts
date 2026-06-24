import assert from "node:assert/strict";
import test from "node:test";
import { safeEstatSourceUrl } from "../lib/sourceUrl";

test("safeEstatSourceUrl allows e-Stat HTTPS URLs", () => {
  assert.equal(
    safeEstatSourceUrl("https://www.e-stat.go.jp/dbview?sid=0003420453"),
    "https://www.e-stat.go.jp/dbview?sid=0003420453",
  );
});

test("safeEstatSourceUrl rejects unsafe or non-e-Stat URLs", () => {
  assert.equal(safeEstatSourceUrl("javascript:alert(1)"), null);
  assert.equal(safeEstatSourceUrl("http://www.e-stat.go.jp/dbview?sid=0003420453"), null);
  assert.equal(safeEstatSourceUrl("https://example.com/dbview?sid=0003420453"), null);
});
