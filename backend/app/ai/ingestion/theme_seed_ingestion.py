"""
Manual, rerunnable seed script for the initial ~28 thematic tags (same "run
by hand" convention as scryfall_ingestion.py/card_embedding_ingestion.py, no
cron/scheduling). For each name in TAG_SEED_DATA not already a Tag row:
generates its description via tag_describer_agent (for stylistic consistency
with future dynamically-proposed tags, not hand-written), upserts the Tag
row, embeds it into the 'theme_seeds' Chroma collection, then classifies it
against 'mtg_cards' via classify_tag. Idempotent -- safe to rerun if
TAG_SEED_DATA changes, existing tags are left untouched.

Entry point: `uv run python -m app.ai.ingestion.theme_seed_ingestion`.
"""

import asyncio

from sqlmodel import select

from app.ai.agents.tag_describer.tag_describer_agent import describe_tag
from app.ai.ingestion.theme_classification import classify_tag, upsert_tag_seed
from app.ai.tools.db import get_tool_session
from app.core.logging import logger
from app.models.labels import Tag

# Andrew may still be editing this list -- treat it as the working set, easy
# to edit later. Just the ~28 tag NAMES; descriptions are always generated
# via tag_describer_agent, never hand-written.
TAG_SEED_DATA: list[str] = [
    "Aristocrats",
    "Spellslinger",
    "Tokens",
    "Voltron",
    "Stax",
    "Group Hug",
    "Combo",
    "Control",
    "Aggro",
    "Midrange",
    "Reanimator",
    "Graveyard",
    "Artifacts Matter",
    "Enchantments Matter",
    "Counters Matter",
    "Tribal",
    "Burn",
    "Mill",
    "Lifegain",
    "Landfall",
    "Blink/Flicker",
    "Sacrifice",
    "Superfriends",
    "Storm",
    "Equipment",
    "Wheel Effects",
    "Extra Turns",
    "Politics",
]


async def run_ingestion() -> int:
    seeded = 0
    async with get_tool_session() as session:
        result = await session.execute(select(Tag))
        existing_tags = list(result.scalars().all())
        existing_names = {t.name.casefold() for t in existing_tags}

        for name in TAG_SEED_DATA:
            if name.casefold() in existing_names:
                logger.info(f"Tag {name!r} already exists, skipping")
                continue

            description = await describe_tag(name, existing_tags)

            tag = Tag(name=name, description=description)
            session.add(tag)
            await session.commit()
            await session.refresh(tag)

            upsert_tag_seed(tag)
            matched = await classify_tag(tag, session)

            existing_tags.append(tag)
            existing_names.add(name.casefold())
            seeded += 1
            logger.info(f"Seeded tag {name!r}: {matched} matched cards")

    logger.info(f"Theme seed ingestion complete: {seeded} tags seeded")
    return seeded


if __name__ == "__main__":
    asyncio.run(run_ingestion())
