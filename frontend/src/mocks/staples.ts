import type { StapleCard } from "../types/mtg";

// TODO: replace with real API call once staples ingestion (Phase 15, currently
// parked) ships. This is hardcoded mock data for UI development only -- do
// not wire this up to a backend endpoint, none exists yet.
export const MOCK_STAPLES: StapleCard[] = [
  {
    card: { id: "mock-sol-ring", name: "Sol Ring", mana_cost: "{1}", type_line: "Artifact", oracle_text: "{T}: Add {C}{C}." },
    rank: 1,
    pct_of_decks: 0.97,
    avg_copies: 1.0,
    owned_quantity: 2,
  },
  {
    card: { id: "mock-command-tower", name: "Command Tower", mana_cost: "", type_line: "Land", oracle_text: "{T}: Add one mana of any color in your commander's color identity." },
    rank: 2,
    pct_of_decks: 0.91,
    avg_copies: 1.0,
    owned_quantity: 0,
  },
  {
    card: { id: "mock-arcane-signet", name: "Arcane Signet", mana_cost: "{1}", type_line: "Artifact", oracle_text: "{T}: Add one mana of any color in your commander's color identity." },
    rank: 3,
    pct_of_decks: 0.84,
    avg_copies: 1.0,
    owned_quantity: 1,
  },
  {
    card: { id: "mock-swords-to-plowshares", name: "Swords to Plowshares", mana_cost: "{W}", type_line: "Instant", oracle_text: "Exile target creature. Its controller gains life equal to its power." },
    rank: 4,
    pct_of_decks: 0.62,
    avg_copies: 1.0,
    owned_quantity: 0,
  },
  {
    card: { id: "mock-lightning-bolt", name: "Lightning Bolt", mana_cost: "{R}", type_line: "Instant", oracle_text: "Lightning Bolt deals 3 damage to any target." },
    rank: 5,
    pct_of_decks: 0.55,
    avg_copies: 1.0,
    owned_quantity: 4,
  },
  {
    card: { id: "mock-counterspell", name: "Counterspell", mana_cost: "{U}{U}", type_line: "Instant", oracle_text: "Counter target spell." },
    rank: 6,
    pct_of_decks: 0.48,
    avg_copies: 1.0,
    owned_quantity: 0,
  },
  {
    card: { id: "mock-wrath-of-god", name: "Wrath of God", mana_cost: "{2}{W}{W}", type_line: "Sorcery", oracle_text: "Destroy all creatures. They can't be regenerated." },
    rank: 7,
    pct_of_decks: 0.41,
    avg_copies: 1.0,
    owned_quantity: 0,
  },
  {
    card: { id: "mock-mountain", name: "Mountain", mana_cost: "", type_line: "Basic Land — Mountain", oracle_text: "{T}: Add {R}." },
    rank: 8,
    pct_of_decks: 0.99,
    avg_copies: 9.6,
    owned_quantity: 12,
  },
];
