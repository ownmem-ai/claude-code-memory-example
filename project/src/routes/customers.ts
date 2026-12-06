import { db } from "../db/index.ts";
import { ok, type Result } from "../lib/result.ts";
import type { Customer } from "../db/index.ts";

export function listCustomers(): Result<Customer[]> {
  return ok(db.customers.all().filter((c) => c.deletedAt === null));
}
