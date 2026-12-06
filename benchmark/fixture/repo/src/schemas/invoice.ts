import { z } from "zod";
export const createInvoiceSchema = z.object({
  customerId: z.string().startsWith("cus_"),
  totalCents: z.number().int().nonnegative(),
});
