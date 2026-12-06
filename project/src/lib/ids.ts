import { ulid } from "ulid";
export type IdPrefix = "inv" | "cus" | "itm";
export const newId = (prefix: IdPrefix) => `${prefix}_${ulid().toLowerCase()}`;
