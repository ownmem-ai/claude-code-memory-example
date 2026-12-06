export type AppError = { code: string; message: string; status: number };
export const appError = (code: string, message: string, status = 400): AppError => ({ code, message, status });
