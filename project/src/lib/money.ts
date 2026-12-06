/** Money is stored as integer cents. */
export type Cents = number & { readonly __brand: "cents" };
export const cents = (n: number): Cents => {
  if (!Number.isInteger(n)) throw new Error("cents must be an integer");
  return n as Cents;
};
export const addCents = (a: Cents, b: Cents): Cents => (a + b) as Cents;
export const formatCents = (c: Cents, currency = "USD") =>
  new Intl.NumberFormat("en-US", { style: "currency", currency }).format(c / 100);
