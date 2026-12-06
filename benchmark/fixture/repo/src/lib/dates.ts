export const nowIso = () => new Date().toISOString();
export const formatDate = (iso: string, locale = "en-US") =>
  new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso));
