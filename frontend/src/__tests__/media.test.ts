import { describe, it, expect } from 'vitest';
import { getMediaUrl } from '../utils/media';
import { API_BASE_URL } from '../services/api';

describe('getMediaUrl', () => {
  it('returns empty string for nullish or empty values', () => {
    expect(getMediaUrl(null)).toBe('');
    expect(getMediaUrl(undefined)).toBe('');
    expect(getMediaUrl('')).toBe('');
  });

  it('injects f_auto,q_auto optimization on Cloudinary upload URLs', () => {
    const raw = 'https://res.cloudinary.com/demo/image/upload/v123/renttogether/calc.jpg';
    expect(getMediaUrl(raw)).toBe(
      'https://res.cloudinary.com/demo/image/upload/f_auto,q_auto/v123/renttogether/calc.jpg'
    );
  });

  it('avoids duplicate Cloudinary transformation segments', () => {
    const alreadyOptimized =
      'https://res.cloudinary.com/demo/image/upload/f_auto,q_auto/v123/renttogether/calc.jpg';
    expect(getMediaUrl(alreadyOptimized)).toBe(alreadyOptimized);
  });

  it('prefixes relative media paths with API_BASE_URL', () => {
    const cleanBase = API_BASE_URL.replace(/\/+$/, '');
    expect(getMediaUrl('/media/items/photo.png')).toBe(`${cleanBase}/media/items/photo.png`);
    expect(getMediaUrl('media/items/photo.png')).toBe(`${cleanBase}/media/items/photo.png`);
  });

  it('preserves blob and data URIs untouched', () => {
    expect(getMediaUrl('blob:http://localhost:5173/abc')).toBe('blob:http://localhost:5173/abc');
    expect(getMediaUrl('data:image/png;base64,AAA')).toBe('data:image/png;base64,AAA');
  });
});
