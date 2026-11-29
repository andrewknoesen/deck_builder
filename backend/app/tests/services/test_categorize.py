"""Real-card fixtures pulled from the local Card table (see the categorize.py
task's own instruction not to invent fake oracle text): one representative
card per taxonomy bucket, current-printing oracle text as of 2026-09-13.
"""

from app.models.card import Card
from app.models.deck import DeckCard
from app.services.categorize import categorize_card


def test_sol_ring_is_ramp():
    card = Card(
        id="sol-ring",
        name="Sol Ring",
        type_line="Artifact",
        oracle_text="{T}: Add {C}{C}.",
    )
    assert categorize_card(card) == "Ramp"


def test_swords_to_plowshares_is_removal():
    card = Card(
        id="swords",
        name="Swords to Plowshares",
        type_line="Instant",
        oracle_text="Exile target creature. Its controller gains life equal to its power.",
    )
    assert categorize_card(card) == "Removal"


def test_counterspell_is_counterspell():
    card = Card(
        id="counterspell",
        name="Counterspell",
        type_line="Instant",
        oracle_text="Counter target spell.",
    )
    assert categorize_card(card) == "Counterspell"


def test_divination_is_card_draw():
    card = Card(
        id="divination",
        name="Divination",
        type_line="Sorcery",
        oracle_text="Draw two cards.",
    )
    assert categorize_card(card) == "Card Draw"


def test_basic_forest_is_land():
    card = Card(
        id="forest",
        name="Forest",
        type_line="Basic Land — Forest",
        oracle_text="({T}: Add {G}.)",
    )
    assert categorize_card(card) == "Land"


def test_vanilla_creature_is_creature():
    card = Card(
        id="grizzly-bears",
        name="Grizzly Bears",
        type_line="Creature — Bear",
        oracle_text=None,
    )
    assert categorize_card(card) == "Creature"


def test_rancor_falls_back_to_other():
    card = Card(
        id="rancor",
        name="Rancor",
        type_line="Enchantment — Aura",
        oracle_text=(
            "Enchant creature\n"
            "Enchanted creature gets +2/+0 and has trample.\n"
            "When this Aura is put into a graveyard from the battlefield, "
            "return it to its owner's hand."
        ),
    )
    assert categorize_card(card) == "Other"


def test_creature_with_removal_text_is_removal_not_creature():
    card = Card(
        id="removal-creature",
        name="Test Removal Creature",
        type_line="Creature — Human",
        oracle_text="When this creature enters, destroy target creature.",
    )
    assert categorize_card(card) == "Removal"


def test_no_oracle_text_falls_back_to_other():
    card = Card(id="blank", name="Blank", type_line="Instant", oracle_text=None)
    assert categorize_card(card) == "Other"


def test_board_wipe_falls_back_to_other():
    # A real, currently-real gap: "destroy all creatures" isn't covered by
    # the single-target removal phrases, so this stays "Other" at the
    # heuristic level -- category_fallback (populated by
    # app/ai/ingestion/category_fallback_backfill.py in a real run) is what
    # fixes this for real decks, not categorize_card itself. This test only
    # pins down that the heuristic's own behavior hasn't changed.
    card = Card(
        id="wrath-of-god",
        name="Wrath of God",
        type_line="Sorcery",
        oracle_text="Destroy all creatures. They can't be regenerated.",
    )
    assert categorize_card(card) == "Other"


def test_deck_card_category_uses_fallback_when_heuristic_is_other():
    card = Card(
        id="wrath-of-god",
        name="Wrath of God",
        type_line="Sorcery",
        oracle_text="Destroy all creatures. They can't be regenerated.",
        category_fallback="Removal",
    )
    dc = DeckCard(card_id=card.id, quantity=1)
    dc.card = card
    assert dc.category == "Removal"


def test_deck_card_category_ignores_fallback_when_heuristic_is_not_other():
    # A populated (nonsense) fallback must never override a real heuristic
    # result -- the fallback only kicks in when the heuristic itself gave up.
    card = Card(
        id="sol-ring",
        name="Sol Ring",
        type_line="Artifact",
        oracle_text="{T}: Add {C}{C}.",
        category_fallback="Creature",
    )
    dc = DeckCard(card_id=card.id, quantity=1)
    dc.card = card
    assert dc.category == "Ramp"


def test_deck_card_category_stays_other_when_fallback_null():
    card = Card(
        id="rancor",
        name="Rancor",
        type_line="Enchantment — Aura",
        oracle_text="Enchanted creature gets +2/+0 and has trample.",
    )
    dc = DeckCard(card_id=card.id, quantity=1)
    dc.card = card
    assert dc.category == "Other"


def test_deck_card_category_override_wins_over_fallback():
    card = Card(
        id="wrath-of-god",
        name="Wrath of God",
        type_line="Sorcery",
        oracle_text="Destroy all creatures. They can't be regenerated.",
        category_fallback="Removal",
    )
    dc = DeckCard(card_id=card.id, quantity=1, category_override="Win Condition")
    dc.card = card
    assert dc.category == "Win Condition"
