export interface ScryfallCardImageUris {
    small: string;
    normal: string;
    large: string;
    png: string;
    art_crop: string;
    border_crop: string;
}

export interface ScryfallCardFace {
    name: string;
    mana_cost?: string;
    type_line?: string;
    oracle_text?: string;
    colors?: string[];
    image_uris?: ScryfallCardImageUris;
}

export interface ScryfallCardPrices {
    usd: string | null;
    usd_foil: string | null;
    usd_etched: string | null;
    eur: string | null;
    eur_foil: string | null;
    tix: string | null;
}

export interface ScryfallCard {
    id: string;
    name: string;
    mana_cost?: string;
    type_line?: string;
    oracle_text?: string;
    colors?: string[];
    produced_mana?: string[];
    image_uris?: ScryfallCardImageUris;
    legalities?: Record<string, string>;
    // Every key here (and `prices` itself) is independently nullable --
    // most cards have `usd` but null foil/etched, some have only eur/tix.
    prices?: ScryfallCardPrices | null;
    // Present for double-faced/split/adventure cards -- each face has its
    // own name/mana_cost/type_line/oracle_text/image_uris. Two faces with
    // the same name (reversible alt-art prints) means there's nothing
    // meaningfully different to flip to; see cardFaces.ts.
    card_faces?: ScryfallCardFace[];
}

// The 9 functional categories a deck card can be resolved to server-side
// (heuristic, or a manual category_override), and the ~28 open-ended
// thematic tags (LLM-classified, growable via POST /tags/propose). Both are
// now backend-sourced (GET /categories/, GET /tags/) -- see useCategories --
// rather than a hardcoded frontend list kept "in sync" by comment.
export interface Category {
    name: string;
    description: string;
    display_order: number;
}

export interface Tag {
    name: string;
    description: string;
}

export interface DeckCard {
    card_id: string;
    quantity: number;
    board: string;
    // Resolved category from the backend (override if set, else heuristic).
    // Absent for a locally-added card until the next autosave round-trip.
    category?: string;
    // Manual override sent back to PUT /decks/{deck_id}; null/undefined means
    // "use the heuristic". Round-tripped so autosave doesn't clobber it.
    category_override?: string | null;
    // Open-ended thematic tags (e.g. "Aristocrats", "Ninjutsu"), LLM-classified
    // server-side. Always an array, empty if none -- never null/undefined.
    tags: string[];
    card?: ScryfallCard; // Joined for UI
}

export interface Deck {
    id?: number;
    title: string;
    format?: string;
    user_id: number;
    cards?: DeckCard[];
}

export interface CollectionCard {
    id: number;
    card_id: string;
    quantity: number;
    card?: ScryfallCard;
}

export interface StapleCard {
    card: ScryfallCard;
    rank: number;
    pct_of_decks: number; // e.g. 0.84 for 84%
    avg_copies: number; // e.g. 1.0, or up to ~9.6 for basic lands
    owned_quantity: number; // 0 if not owned at all
}

export interface DeckStatsRecommendation {
    land_count: number;
    ramp_count: number;
    cantrip_count: number;
    reasoning: string;
}

export interface DeckStatsDrawOdds {
    opening_hand: {
        lands_at_least_2: number;
        lands_at_least_3: number;
        lands_at_least_4: number;
    };
    on_curve: {
        turn_3_land_drop: number;
        turn_4_land_drop: number;
    };
}

export interface DeckStatsResponse {
    total_cards: number;
    mana_curve: Record<string, number>;
    average_cmc: number;
    recommendations: DeckStatsRecommendation;
    color_stats?: Record<string, { pips: number; sources: number; recommended_sources: number }>;
    draw_odds?: DeckStatsDrawOdds;
    total_value_usd?: number;
}
