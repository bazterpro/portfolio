import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    coverage: {
      provider: 'istanbul',
      include: ['generated-quality/portfolio.js'],
      reporter: ['text', 'json-summary'],
    },
  },
});
