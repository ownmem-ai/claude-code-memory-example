import type { Cents } from "../lib/money.ts";

export type Customer = { id: string; name: string; email: string; createdAt: string; deletedAt: string | null };
export type Invoice = { id: string; customerId: string; totalCents: Cents; issuedAt: string; paidAt: string | null };

const customers = new Map<string, Customer>();
const invoices = new Map<string, Invoice>();

export const db = {
  customers: {
    get: (id: string) => customers.get(id) ?? null,
    put: (c: Customer) => void customers.set(c.id, c),
    all: () => [...customers.values()],
  },
  invoices: {
    get: (id: string) => invoices.get(id) ?? null,
    put: (i: Invoice) => void invoices.set(i.id, i),
    all: () => [...invoices.values()],
  },
};
