import { afterEach, describe, expect, it, vi } from 'vitest'

describe('config', () => {
  afterEach(() => {
    vi.unstubAllEnvs()
    vi.resetModules()
  })

  it('uses defaults when env is unset or empty', async () => {
    vi.stubEnv('PORT', '')
    const { config } = await import('./config.ts')
    expect(config.port).toBe(8080)
  })

  it('reads overrides from env', async () => {
    vi.stubEnv('PORT', '9000')
    const { config } = await import('./config.ts')
    expect(config.port).toBe(9000)
  })

  it('rejects non-numeric values', async () => {
    vi.stubEnv('PORT', 'abc')
    await expect(import('./config.ts')).rejects.toThrow(
      /PORT must be an integer/,
    )
  })
})
