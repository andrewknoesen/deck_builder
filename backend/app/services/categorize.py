"""Functional card categorization.

Computed on read from a `Card`'s type_line/oracle_text -- never stored on the
`Card` table itself. Same style as `services/stats.py`'s ramp/cantrip
detection: lowercase substring matching, first-matching-rule-wins.
"""

from typing import TYPE_CHECKING

# Type-only: app.models.deck imports this module, so a runtime import here is a
# cycle that breaks anything importing categorize first (e.g. `alembic heads`).
if TYPE_CHECKING:
    from app.models.card import Card

CATEGORIES = [
    "Ramp",
    "Removal",
    "Card Draw",
    "Counterspell",
    "Protection",
    "Creature",
    "Win Condition",
    "Land",
    "Other",
]

_REMOVAL_PHRASES = (
    "destroy target creature",
    "destroy target permanent",
    "destroy target artifact",
    "destroy target enchantment",
    "exile target creature",
    "exile target permanent",
)

_PROTECTION_PHRASES = ("hexproof", "indestructible", "protection from")

# Deliberately narrow: only cards that explicitly say so in their own text.
# "Win Condition" is otherwise too fuzzy to heuristically detect (most real
# finishers just look like big creatures/spells) -- see categorize_card's
# docstring for why this bucket stays small rather than guessing on power level.
_WIN_CONDITION_PHRASES = ("you win the game", "each opponent loses the game")

# (name, description, display_order) for the 9 Category rows -- seeded once
# by the Phase 19 migration via op.bulk_insert. This is the single source of
# truth for that seed data; the migration imports this constant rather than
# duplicating the text inline.
CATEGORY_SEED_DATA: list[tuple[str, str, int]] = [
    (
        "Ramp",
        "Cards that accelerate mana production, letting a deck cast bigger spells ahead of its natural curve.",
        0,
    ),
    (
        "Removal",
        "Cards that destroy or exile an opponent's creatures or other permanents.",
        1,
    ),
    (
        "Card Draw",
        "Cards that draw extra cards, refilling the hand with resources.",
        2,
    ),
    (
        "Counterspell",
        "Instants that counter an opponent's spell before it resolves.",
        3,
    ),
    (
        "Protection",
        "Cards that grant hexproof, indestructible, or protection to shield a permanent from removal.",
        4,
    ),
    (
        "Creature",
        "Creature cards that provide board presence and combat threats.",
        5,
    ),
    (
        "Win Condition",
        "Cards whose text explicitly states an alternate way to win the game.",
        6,
    ),
    (
        "Land",
        "Land cards that produce mana and form the deck's mana base.",
        7,
    ),
    (
        "Other",
        "Cards that don't fit cleanly into any of the other functional categories.",
        8,
    ),
]


def categorize_card(card: "Card") -> str:
    """Classify a card into the fixed taxonomy via heuristics.

    Ordering matters: more specific functional roles (removal, ramp, etc.)
    are checked before the generic "Creature" bucket, so e.g. a creature
    with "destroy target creature" in its text is Removal, not Creature.
    """
    type_line = (card.type_line or "").lower()
    oracle = (card.oracle_text or "").lower()

    if "land" in type_line:
        return "Land"

    if "counter target spell" in oracle:
        return "Counterspell"

    if any(phrase in oracle for phrase in _WIN_CONDITION_PHRASES):
        return "Win Condition"

    if any(phrase in oracle for phrase in _REMOVAL_PHRASES):
        return "Removal"

    if (
        "draw a card" in oracle
        or "draw two cards" in oracle
        or "draw three cards" in oracle
    ):
        return "Card Draw"

    # Mirrors stats.py's existing ramp heuristic (mana-producing text).
    if "add {" in oracle:
        return "Ramp"

    if any(phrase in oracle for phrase in _PROTECTION_PHRASES):
        return "Protection"

    if "creature" in type_line:
        return "Creature"

    return "Other"
