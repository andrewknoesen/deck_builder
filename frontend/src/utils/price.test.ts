import { describe, expect, it } from 'vitest';
import type { ScryfallCardPrices } from '../types/mtg';
import { displayPrice, tcgplayerSearchUrl } from './price';

const prices = (set: Partial<ScryfallCardPrices>): ScryfallCardPrices => ({
  usd: null,
  usd_foil: null,
  usd_etched: null,
  eur: null,
  eur_foil: null,
  tix: null,
  ...set,
});

describe('displayPrice', () => {
  it('returns null when nothing is priced', () => {
    expect(displayPrice(undefined)).toBeNull();
    expect(displayPrice(null)).toBeNull();
    expect(displayPrice(prices({}))).toBeNull();
  });

  it('prefers any usd finish, then eur, then tix', () => {
    expect(displayPrice(prices({ usd: '1.70', eur: '1.20' }))).toBe('$1.70');
    expect(displayPrice(prices({ usd_foil: '4.00', eur: '1.20' }))).toBe('$4.00');
    expect(displayPrice(prices({ eur: '17.81', tix: '0.02' }))).toBe('€17.81');
    expect(displayPrice(prices({ tix: '0.02' }))).toBe('0.02 tix');
  });
});

it('tcgplayerSearchUrl escapes split-card names', () => {
  expect(tcgplayerSearchUrl('Fire // Ice')).toMatch(/q=Fire%20%2F%2F%20Ice$/);
});
