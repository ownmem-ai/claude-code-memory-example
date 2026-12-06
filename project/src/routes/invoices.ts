import { db } from "../db/index.ts";
import { createInvoiceSchema } from "../schemas/invoice.ts";
import { ok, err, type Result } from "../lib/result.ts";
import { appError } from "../errors.ts";
import { newId } from "../lib/ids.ts";
import { cents } from "../lib/money.ts";
import { nowIso } from "../lib/dates.ts";
import type { Invoice } from "../db/index.ts";

export function createInvoice(input: unknown): Result<Invoice> {
  const parsed = createInvoiceSchema.safeParse(input);
  if (!parsed.success) return err(appError("invalid-invoice", parsed.error.message));
  const inv: Invoice = { id: newId("inv"), customerId: parsed.data.customerId, totalCents: cents(parsed.data.totalCents), issuedAt: nowIso(), paidAt: null };
  db.invoices.put(inv);
  return ok(inv);
}
