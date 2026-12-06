import { test } from "node:test";
import assert from "node:assert/strict";
import { cents, addCents } from "./money.ts";

test("addCents adds integers", () => {
  assert.equal(addCents(cents(150), cents(250)), 400);
});
