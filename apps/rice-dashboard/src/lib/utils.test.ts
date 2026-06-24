import assert from "node:assert/strict";
import test from "node:test";
import { formatPrice } from "./utils";

test("formatPrice rounds fractional yen values to whole yen", () => {
  assert.equal(formatPrice(3002.356), "3,002円");
  assert.equal(formatPrice(3002.5), "3,003円");
});

