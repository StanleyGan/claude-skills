function int(name: string, fallback: number): number {
  const raw = process.env[name]
  if (raw === undefined || raw === '') return fallback
  const value = Number.parseInt(raw, 10)
  if (Number.isNaN(value))
    throw new Error(`${name} must be an integer, got "${raw}"`)
  return value
}

export const config = {
  environment: process.env.NODE_ENV || 'development',
  port: int('PORT', 8080),
  logLevel: process.env.LOG_LEVEL || 'info',
  requestTimeoutMs: int('REQUEST_TIMEOUT_MS', 30_000),
} as const
