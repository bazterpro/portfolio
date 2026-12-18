import { afterEach, beforeEach, expect, test, vi } from 'vitest';

const labels = new Map();

beforeEach(() => {
  vi.resetModules();
  for (const id of ['total-visits', 'visitor-country', 'country-visits']) {
    labels.set(id, { textContent: '' });
  }
  vi.stubGlobal('document', { getElementById: (id) => labels.get(id) });
});

afterEach(() => vi.unstubAllGlobals());

test('displays visit counts and the country returned by the primary provider', async () => {
  const fetch = vi.fn(async (url) => ({
    ok: true,
    json: async () => url.includes('geolocation-db.com')
      ? { country_code: 'UA', country_name: 'Ukraine' }
      : { count: 1234 },
  }));
  vi.stubGlobal('fetch', fetch);

  await import('../generated-quality/portfolio.js');
  await vi.waitFor(() => {
    expect(labels.get('total-visits').textContent).toBe('1,234');
    expect(labels.get('visitor-country').textContent).toBe('Ukraine');
    expect(labels.get('country-visits').textContent).toBe('1,234');
  });
  expect(fetch).toHaveBeenCalledWith(expect.stringContaining('/country-ua/up'), { cache: 'no-store' });
});

test('shows a fallback value when all providers are unavailable', async () => {
  const fetch = vi.fn(async () => ({ ok: false }));
  vi.stubGlobal('fetch', fetch);

  await import('../generated-quality/portfolio.js');
  await vi.waitFor(() => {
    expect(labels.get('total-visits').textContent).toBe('N/A');
    expect(labels.get('visitor-country').textContent).toBe('N/A');
    expect(labels.get('country-visits').textContent).toBe('N/A');
  });
  expect(fetch).toHaveBeenCalledWith('https://api.country.is/', { cache: 'no-store' });
});
