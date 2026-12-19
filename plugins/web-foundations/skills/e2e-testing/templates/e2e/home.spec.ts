import { expect, test } from '@playwright/test'

test('home page loads and the counter works', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
  const button = page.getByRole('button', { name: /count is/i })
  await button.click()
  await expect(button).toHaveText('Count is 1')
})
