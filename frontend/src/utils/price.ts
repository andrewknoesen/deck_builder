import type { ScryfallCardPrices } from "../types/mtg";

// USD display price, falling back to eur/tix if usd is unset (paper-unavailable
// prints Scryfall still tracks digitally). Returns null if nothing is priced.
export const displayPrice = (prices?: ScryfallCardPrices | null): string | null => {
  if (!prices) return null;
  const usd = prices.usd ?? prices.usd_foil ?? prices.usd_etched;
  if (usd) return `$${usd}`;
  if (prices.eur) return `€${prices.eur}`;
  if (prices.tix) return `${prices.tix} tix`;
  return null;
};

export const tcgplayerSearchUrl = (cardName: string): string =>
  `https://www.tcgplayer.com/search/magic/product?q=${encodeURIComponent(cardName)}`;
