# Graph Report - deck_builder  (2026-11-29)

## Corpus Check
- 247 files · ~112,151 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1665 nodes · 3413 edges · 160 communities (132 shown, 28 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 279 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7cf842f8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ScryfallService
- test_goldfish_actions.py
- routes/goldfish.py
- decks.py
- PipelineContext
- EmbeddingModel
- User
- mtg.ts
- GoldfishSessionPage.tsx
- Card
- tag_describer_agent.py
- 2. Color Distribution (Pip Count vs. Sources)
- compilerOptions
- routes/collection.py
- add_to_collection
- test_rules_ingestion.py
- test_scryfall_ingestion.py
- routes/ai.py
- config.py
- dependencies
- client.ts
- compilerOptions
- test_deck_import.py
- devDependencies
- DeckStats.tsx
- test_ai.py
- test_goldfish.py
- StaplesPanel.tsx
- calculate_cmc
- test_decks.py
- DeckBuilder.tsx
- Phase 3 — Practice Mode: branching action tree for goldfishing (after Phase 2)
- parse_decklist
- deck_builder
- test_goldfish_analytics.py
- Deck Import Feature Design
- AI Rulings Agent Design
- DeckAdvisor.tsx
- MainLayout.tsx
- App.tsx
- Phase 10 — Central project wiki (shipped, 2026-08-23)
- MTG Deck Builder
- Directory Structure
- import_deck
- De-genericizing the UI: why it still reads "AI-generated"
- deck_builder — Memory (phase history archive)
- ingest_rules.py
- Authentication Architecture & Implementation Guide
- detailed Components
- package.json
- Phase 9 — Expose deck_builder's tools via MCP (shipped, 2026-08-23)
- Phase 7 — Goldfish session analytics (shipped, 2026-08-15)
- Phase 8 — Total mana spent tracker (shipped, 2026-08-23)
- Path to Development
- Ponytail
- Implementation Guide: MTG Rules Ingestion Pipeline
- workflows/renovate.json
- Phase 6 — Per-card synergy lookup (shipped, 2026-08-16)
- docs/README.md
- deck_builder docs index
- Phase 5 — AI-assisted card search for deck building (shipped, 2026-08-12)
- MTG Deck Builder - Architecture
- Phase 1 — AI Deck Advisor (done, 2026-07-26)
- Phase 4 — Scryfall bulk-data ingestion pipeline (partially done, 2026-07-27)
- env.py
- card.py
- test_create_user
- mtg-ux.md
- deck_builder — Plan
- Phase 2 — Deck Import (done, 2026-07-08)
- P4 — Collapse the single-member uv workspace (found mid-cleanup, not in original scope)
- mtg-ai-engineer.md
- mtg-architect.md
- mtg-backend.md
- mtg-devops.md
- mtg-em.md
- mtg-frontend.md
- mtg-integrations.md
- mtg-maths.md
- mtg-qa.md
- Phase 11 — De-genericize the rest of the app (item 4 of docs/UI_DEGENERIC_DESIGN.md) (shipped, 2026-08-23)
- Deck
- describe_tag
- labels.py
- types.py
- tsconfig.json
- ProcessedChunk
- scripts/dev.sh
- format.sh
- lint.sh
- test.sh
- test_rules_embedding.sh
- backend-dev.sh
- backend-format.sh
- backend-lint.sh
- backend-test.sh
- bin/dev.sh
- frontend-dev.sh
- start-compose.sh
- @emotion/styled
- eslint-plugin-react-refresh
- ChromaVectorStore
- propose_tag
- globals
- logging.py
- Phases 12-19 — Pricing, categories, AI features, tags (built 2026-09-12 to 2026-09-13)
- routes/tags.py
- renovate.json
- Tag
- mtg-deck-builder-backend
- test_legalities.py
- test_tags.py
- WebSource
- P3 — Housekeeping
- check.sh
- Run the app
- Check
- ruff-check.sh
- new-agent/SKILL.md
- new-migration/SKILL.md
- ship-phase/SKILL.md
- eslint-plugin-react-hooks
- lucide-react
- react
- @vitejs/plugin-react
- vitest

## God Nodes (most connected - your core abstractions)
1. `Card` - 104 edges
2. `User` - 86 edges
3. `ProcessedChunk` - 53 edges
4. `PipelineContext` - 51 edges
5. `ScryfallService` - 33 edges
6. `Deck` - 29 edges
7. `IngestionDocument` - 28 edges
8. `ChromaVectorStore` - 28 edges
9. `Tag` - 25 edges
10. `useCardHover()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `test_abc_enforcement()` --uses--> `SectionParser`  [INFERRED]
  backend/tests/test_ingestion_abcs.py → backend/app/ai/ingestion/base.py
- `_build_describe_context()` --uses--> `Tag`  [INFERRED]
  backend/app/ai/agents/tag_describer/tag_describer_agent.py → backend/app/models/labels.py
- `describe_tag()` --uses--> `Tag`  [INFERRED]
  backend/app/ai/agents/tag_describer/tag_describer_agent.py → backend/app/models/labels.py
- `MtgGlossaryParser` --uses--> `IngestionDocument`  [INFERRED]
  backend/app/ai/ingestion/rules_ingestion.py → backend/app/ai/ingestion/base.py
- `MtgRuleParser` --uses--> `IngestionDocument`  [INFERRED]
  backend/app/ai/ingestion/rules_ingestion.py → backend/app/ai/ingestion/base.py

## Import Cycles
- None detected.

## Communities (160 total, 28 thin omitted)

### Community 0 - "ScryfallService"
Cohesion: 0.05
Nodes (61): _card_to_dict(), _doc_to_card(), _format_card(), Splits a card_rag document ('name\\ntype_line\\noracle_text') back into the…, Finds cards by what they DO semantically -- synergy, mechanics, effects --…, Searches for cards matching a query (Scryfall search syntax). Plain name…, search_cards(), search_cards_semantic() (+53 more)

### Community 1 - "test_goldfish_actions.py"
Cohesion: 0.11
Nodes (64): _cast(), _get_root(), _make_deck_for_user(), _make_deck_with_cards(), _make_deck_with_mana_cards(), _make_deck_with_many_cards(), _make_two_deck_session(), _move_to_hand() (+56 more)

### Community 2 - "routes/goldfish.py"
Cohesion: 0.07
Nodes (62): add_node(), create_session(), delete_node(), get_analytics(), _get_owned_session(), get_session_tree(), list_sessions(), AsyncSession (+54 more)

### Community 3 - "decks.py"
Cohesion: 0.25
Nodes (13): DeckBase, DeckCard, DeckCardBase, DeckCardCreate, DeckCardPublic, DeckCreate, DeckPublic, DeckUpdate (+5 more)

### Community 4 - "PipelineContext"
Cohesion: 0.19
Nodes (14): IngestionDocument, BaseModel, Represents a raw or partially processed document in the ingestion pipeline., Parses a section document into a list of processed chunks., PipelineContext, Context object to hold shared state/metadata throughout the pipeline execution., MockParser, MockSource (+6 more)

### Community 5 - "EmbeddingModel"
Cohesion: 0.12
Nodes (15): ABC, RAGService, Retrieves relevant text chunks for a given query., Abstract base class for RAG (Retrieval-Augmented Generation) services., CardRAG, Retrieval-Augmented Generation over MTG card oracle text -- finds cards by what…, Retrieves top-k semantically relevant cards for the query. Returns a list of…, Retrieval-Augmented Generation for MTG Rules. (+7 more)

### Community 6 - "User"
Cohesion: 0.15
Nodes (18): create_initial_data(), main(), SQLModel, User, mock_scryfall(), AsyncClient, asyncio, fixture (+10 more)

### Community 7 - "mtg.ts"
Cohesion: 0.17
Nodes (22): CollectionCardComponent, CollectionCardProps, DeckBuilderSearch(), DeckBuilderSearchProps, DeckCard, SearchCard, SearchCardProps, CardHoverContext (+14 more)

### Community 8 - "GoldfishSessionPage.tsx"
Cohesion: 0.11
Nodes (23): CARD_SIZES, CardThumb(), GoldfishPlayerBoardProps, GoldfishPlaymat(), GoldfishPlaymatProps, GoldfishRulesChat(), GoldfishRulesChatProps, Message (+15 more)

### Community 9 - "Card"
Cohesion: 0.06
Nodes (57): _chunk_for_card(), embed_and_upsert(), fetch_unique_cards(), AsyncSession, One row per unique card name -- the same func.min(Card.id)-grouped-by-name…, Embeds name + type_line + oracle_text. Uses the card's *name* as the Chroma…, Embeds and upserts cards in batches into the given vector store., Embeds every unique card name in the local Card table (populated by… (+49 more)

### Community 10 - "tag_describer_agent.py"
Cohesion: 0.19
Nodes (7): Agent, make_agent(), Thin factory for this codebase's ADK Agent instances: Gemini model from…, lookup_glossary_term(), query_comprehensive_rules(), Looks up a term in the Magic: The Gathering Glossary., Searches the Magic: The Gathering Comprehensive Rules for relevant sections.

### Community 11 - "2. Color Distribution (Pip Count vs. Sources)"
Cohesion: 0.07
Nodes (27): 1. Mana Curve, 2. Color Distribution (Pip Count vs. Sources), 3. Land Count Recommendations, 4. Draw Probability (Hypergeometric Distribution), 5. Proposed Backend Implementation, A. Colored Pips (Requirements), Algorithm, Algorithm (+19 more)

### Community 12 - "compilerOptions"
Cohesion: 0.07
Nodes (26): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection, moduleResolution (+18 more)

### Community 13 - "routes/collection.py"
Cohesion: 0.13
Nodes (17): get_current_user(), AsyncSession, User, Get the current user. NOTE: This is a SIMPLIFIED implementation for…, login_access_token(), post, OAuth2 compatible token login, get an access token for future requests., create_user() (+9 more)

### Community 14 - "add_to_collection"
Cohesion: 0.14
Nodes (18): add_to_collection(), AsyncSession, delete, get, patch, post, User, Remove an item from the collection. (+10 more)

### Community 15 - "test_rules_ingestion.py"
Cohesion: 0.14
Nodes (21): ABC, Abstract base class for parsing sections into granular chunks (e.g., individual…, SectionParser, MtgGlossaryParser, MtgRuleParser, MtgRulesContentSplitter, Parses the 'Rules' section into individual rules., Parses the 'Glossary' section into terms. (+13 more)

### Community 16 - "test_scryfall_ingestion.py"
Cohesion: 0.12
Nodes (29): _card_row(), download_bulk_cards(), fetch_bulk_data_uri(), Any, AsyncClient, AsyncSession, Refreshes the local `Card` table from Scryfall's `default_cards` bulk file.…, Looks up the current download URL for a Scryfall bulk-data file. Scryfall… (+21 more)

### Community 17 - "routes/ai.py"
Cohesion: 0.21
Nodes (19): Run one stateless turn and return the agent's final text ("" if it produced…, run_agent(), _build_chat_message(), chat_assistant(), generate_primer(), AsyncSession, post, User (+11 more)

### Community 18 - "config.py"
Cohesion: 0.13
Nodes (16): health_check(), lifespan(), get, redirect_to_docs(), root(), get_scryfall_service(), mock_scryfall(), AsyncClient (+8 more)

### Community 19 - "dependencies"
Cohesion: 0.09
Nodes (23): axios, @emotion/react, dependencies, axios, @emotion/react, @mui/icons-material, @mui/material, react-dom (+15 more)

### Community 20 - "client.ts"
Cohesion: 0.13
Nodes (16): apiClient, DeckImportModal(), DeckImportModalProps, DeckImportResponse, DeckListItem(), DeckListItemProps, DeckPrimer(), DeckPrimerProps (+8 more)

### Community 21 - "compilerOptions"
Cohesion: 0.09
Nodes (22): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, moduleResolution, noEmit (+14 more)

### Community 22 - "test_deck_import.py"
Cohesion: 0.23
Nodes (21): _card(), _collection_mock(), _create_user(), mock_scryfall(), AsyncClient, asyncio, fixture, User (+13 more)

### Community 23 - "devDependencies"
Cohesion: 0.09
Nodes (23): autoprefixer, eslint, @eslint/js, devDependencies, autoprefixer, eslint, @eslint/js, postcss (+15 more)

### Community 24 - "DeckStats.tsx"
Cohesion: 0.13
Nodes (17): DeckCardProps, DeckConstructionGuide(), DeckConstructionGuideProps, DeckStats(), DeckStatsProps, DrawProbabilityStats(), DrawProbabilityStatsProps, ColorStats (+9 more)

### Community 25 - "test_ai.py"
Cohesion: 0.23
Nodes (18): _fake_run_async_returning(), mock_scryfall(), AsyncClient, asyncio, fixture, The session's user_id must be the authenticated user's real id, not the old…, The deck's format is threaded into the agent context so it can filter…, When a Practice Mode session hands over its board state via context_cards, the… (+10 more)

### Community 26 - "test_goldfish.py"
Cohesion: 0.33
Nodes (18): _make_user_and_deck(), AsyncClient, asyncio, Trackers are a free-form key->value map (life, poison, storm count, whatever) —…, Regression test: deck_id/opponent_deck_id had no ON DELETE rule, so Postgres's…, test_add_node_to_nonexistent_parent_404(), test_add_root_and_branching_nodes(), test_cannot_access_another_users_session() (+10 more)

### Community 27 - "StaplesPanel.tsx"
Cohesion: 0.23
Nodes (8): CardGlyphIcon(), FORMATS_WITH_STAPLES, TODO: replace with a real query keyed on `format` once staples ingestion, StaplesPanel(), MOCK_STAPLES, TODO: replace with real API call once staples ingestion (Phase 15, currently, StapleCard, FORMATS

### Community 28 - "calculate_cmc"
Cohesion: 0.31
Nodes (9): calculate_cmc(), Parse a Scryfall-style mana cost string (e.g. "{2}{G}", "{X}{R}") into its mana…, The fixed bug: {X} must be 0, not 1 like other bracket symbols., test_colored_pip_contributes_one(), test_empty_or_none_mana_cost_is_zero(), test_generic_mana_sums_numbers(), test_hybrid_mana_contributes_one(), test_phyrexian_mana_contributes_one() (+1 more)

### Community 29 - "test_decks.py"
Cohesion: 0.53
Nodes (9): AsyncClient, asyncio, AsyncSession, test_cannot_access_another_users_deck(), test_create_deck_syncs_reversible_card_using_front_face_fields(), test_create_deck_with_cards(), test_get_deck_by_id(), test_read_decks() (+1 more)

### Community 30 - "DeckBuilder.tsx"
Cohesion: 0.17
Nodes (15): BinderGlyphIcon(), BranchGlyphIcon(), CardStackGlyphIcon(), ManaCurveGlyphIcon(), useCategories(), useDebounce(), BOARD_SECTIONS, DeckBuilder() (+7 more)

### Community 31 - "Phase 3 — Practice Mode: branching action tree for goldfishing (after Phase 2)"
Cohesion: 0.12
Nodes (16): Concrete steps, Design, Ground truth this plan is built on, Ground truth this plan is built on, Phase 3 — Practice Mode: branching action tree for goldfishing (after Phase 2), Phase 3a follow-up: usability feedback from actually using it, Phase 3a — Manual action log + branching tree (done, 2026-07-26), Phase 3b — Assisted simulator (done, 2026-07-26) (+8 more)

### Community 32 - "parse_decklist"
Cohesion: 0.24
Nodes (13): parse_decklist(), ParsedDeck, ParsedEntry, Parse a pasted decklist (simple list or MTGA export format) into structured…, Resolve parsed entries to Scryfall card IDs via the batch /cards/collection…, resolve_entries(), ResolvedEntry, test_about_name_header_sets_deck_name() (+5 more)

### Community 33 - "deck_builder"
Cohesion: 0.13
Nodes (13): Agent Layer, Architecture, deck_builder, Documentation, graphify, Key Conventions, Skills, Subagent roster (+5 more)

### Community 34 - "test_goldfish_analytics.py"
Cohesion: 0.46
Nodes (13): _add_node(), _create_session(), _get_analytics(), _make_deck_for_user(), _make_user_and_deck(), AsyncClient, asyncio, User (+5 more)

### Community 35 - "Deck Import Feature Design"
Cohesion: 0.14
Nodes (13): 1. Feature Overview, 2. Frontend Design, 3. Backend Design, 4. Task Breakdown, API Endpoint, Backend Agent, Component: `DeckImportModal`, Deck Import Feature Design (+5 more)

### Community 36 - "AI Rulings Agent Design"
Cohesion: 0.14
Nodes (13): 1. Overview, 2.1. Knowledge Base, 2.2. The Pipeline, 2. Architecture & Data Strategy (Cost-Optimized), 3. Workflow & Task Order, 4. Implementation Details for @[/mtg-ai-engineer], AI Rulings Agent Design, Cost Control (+5 more)

### Community 37 - "DeckAdvisor.tsx"
Cohesion: 0.20
Nodes (10): ChatBubble(), ChatBubbleProps, Message, ChatInput(), ChatInputProps, DeckAdvisor(), DeckAdvisorProps, Message (+2 more)

### Community 38 - "MainLayout.tsx"
Cohesion: 0.21
Nodes (9): MainLayout(), Sidebar(), SidebarProps, AuthProvider(), User, AuthContext, AuthContextType, useAuth() (+1 more)

### Community 39 - "App.tsx"
Cohesion: 0.15
Nodes (13): App(), queryClient, CardHoverPreview(), CardHoverProvider(), filter, TagCard, TagCardTile(), TagOption (+5 more)

### Community 40 - "Phase 10 — Central project wiki (shipped, 2026-08-23)"
Cohesion: 0.17
Nodes (12): Concrete steps (as implemented), Design, Follow-up, same day: mermaid architecture diagram, Follow-up, same day: pivot to an actual hosted mkdocs wiki, Follow-up, same day: two dead links found on the live site, Follow-up, same day: UI_DEGENERIC_DESIGN.md's own status banner was wrong, Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process) (+4 more)

### Community 41 - "MTG Deck Builder"
Cohesion: 0.17
Nodes (12): Backend, Frontend, 🛠️ Getting Started, Infrastructure, 🔑 Key Features, MTG Deck Builder, Prerequisites, 🏗️ Project Structure (+4 more)

### Community 42 - "Directory Structure"
Cohesion: 0.18
Nodes (10): 1. `types.py`, 2. `vector_store/`, 3. `ingestion/`, 4. `rag/`, 5. `agents/`, 6. `tools/`, AI Module Documentation, `backend/app/mcp/` — exposing these tools outside ADK (+2 more)

### Community 43 - "import_deck"
Cohesion: 0.15
Nodes (25): create_deck(), delete_deck(), get_deck_stats(), import_deck(), AsyncSession, Deck, delete, get (+17 more)

### Community 44 - "De-genericizing the UI: why it still reads "AI-generated""
Cohesion: 0.18
Nodes (10): 1. Font — ✅ fixed, 2026-08-06, 2. Layout — ✅ fixed, 2026-08-06 (landing page) + 2026-08-23 (rest of the app, item 4), 3. Copy — ✅ fixed, 2026-08-06, 4. Color — ✅ deliberately overridden, still not the tell, De-genericizing the UI: why it still reads "AI-generated", Sources, Suggested order of work, The four tells, and where this codebase has each one (+2 more)

### Community 45 - "deck_builder — Memory (phase history archive)"
Cohesion: 0.15
Nodes (13): deck_builder — Memory (phase history archive), Fixed: `mtg-chromadb` container reporting `unhealthy` (2026-07-30), P0 — Actually broken, P1 — Docs that actively mislead, P2 — Dead scaffolding: resolved, Repo maintenance pass (2026-11-29), [x] Delete and rewrite `docs/ARCHITECTURE.md` and `docs/AI_ARCHITECTURE.md`, [x] Delete `BaseAgent`/`BaseTool` in `backend/app/ai/agents/core/base.py` (+5 more)

### Community 46 - "ingest_rules.py"
Cohesion: 0.22
Nodes (7): DocEmbeddingFunction, download_rules(), ingest_rules(), parse_rules(), Downloads the comprehensive rules text., Parses rules into chunks., Embeds rules and saves to ChromaDB.

### Community 47 - "Authentication Architecture & Implementation Guide"
Cohesion: 0.20
Nodes (9): 1. Google Project Setup, 2. Backend Implementation, 3. Frontend Implementation, API Contract, Architecture Overview, Authentication Architecture & Implementation Guide, Data Models, User (Backend) (+1 more)

### Community 48 - "detailed Components"
Cohesion: 0.20
Nodes (9): 1. File Reader, 2. Content Type Splitter, 3. Rule Parser, 4. Embedding, 5. Storage (ChromaDB), Architecture Overview, detailed Components, MTG Rules Ingestion Pipeline Design (+1 more)

### Community 49 - "package.json"
Cohesion: 0.18
Nodes (10): name, private, scripts, build, dev, lint, preview, test (+2 more)

### Community 50 - "Phase 9 — Expose deck_builder's tools via MCP (shipped, 2026-08-23)"
Cohesion: 0.20
Nodes (10): Concrete steps (once the interview above resolves), Design, Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process), Open questions for the product-owner interview, Phase 9 — Expose deck_builder's tools via MCP (shipped, 2026-08-23), Research: how an MCP server actually gets built, and what ADK offers, Shipped: as designed, one version pin and one real bug found live (+2 more)

### Community 51 - "Phase 7 — Goldfish session analytics (shipped, 2026-08-15)"
Cohesion: 0.20
Nodes (10): Concrete steps (once the interview below resolves), Design, Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process), Open questions for the product-owner interview, Phase 7 — Goldfish session analytics (shipped, 2026-08-15), Shipped: backend then frontend, no deviation on scope, Status (+2 more)

### Community 52 - "Phase 8 — Total mana spent tracker (shipped, 2026-08-23)"
Cohesion: 0.20
Nodes (10): Concrete steps (per the interview outcome above), Design, Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process), Open questions for the product-owner interview, Phase 8 — Total mana spent tracker (shipped, 2026-08-23), Shipped: as designed, no scope deviation, Status (+2 more)

### Community 53 - "Path to Development"
Cohesion: 0.22
Nodes (8): Database Migrations, Features, 🛠️ Helper Scripts, Initial Setup, MTG Deck Builder Backend, Path to Development, Running Tests, Running the API

### Community 54 - "Ponytail"
Cohesion: 0.22
Nodes (8): Boundaries, Intensity, Output, Persistence, Ponytail, Rules, The ladder, When NOT to be lazy

### Community 55 - "Implementation Guide: MTG Rules Ingestion Pipeline"
Cohesion: 0.22
Nodes (8): 1. Setup Data Directory, 2. Create Parsing Logic (`backend/app/ai/ingestion/rules_parser.py`), 3. Implement Embeddings & Storage (`backend/app/ai/ingestion/rules_ingestion.py`), Implementation Guide: MTG Rules Ingestion Pipeline, Next Steps, Prerequisites, Step-by-Step Implementation, Verification Scenarios

### Community 56 - "workflows/renovate.json"
Cohesion: 0.22
Nodes (8): extends, ignorePaths, packageRules, prHourlyLimit, timezone, config:base, docs/**, examples/**

### Community 57 - "Phase 6 — Per-card synergy lookup (shipped, 2026-08-16)"
Cohesion: 0.22
Nodes (9): Design, Files touched (if the recommended default is confirmed), Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process), Open question for the product-owner interview, Phase 6 — Per-card synergy lookup (shipped, 2026-08-16), Shipped: built exactly per Design, no deviation, Status (+1 more)

### Community 58 - "docs/README.md"
Cohesion: 0.25
Nodes (5): MCP server, Pointing an MCP client at it, Running it, Trust boundary, What's exposed

### Community 59 - "deck_builder docs index"
Cohesion: 0.22
Nodes (9): Architecture and current API/data-model shape, deck_builder docs index, Expanding this project, Exploring the codebase structurally, How this project makes decisions, Skills, gate and CI, Start here, Subsystem design docs (+1 more)

### Community 60 - "Phase 5 — AI-assisted card search for deck building (shipped, 2026-08-12)"
Cohesion: 0.25
Nodes (8): Design, Ground truth this plan is built on, Interview outcome (resolved before writing code, per-phase process), Open questions for the product-owner interview, Phase 5 — AI-assisted card search for deck building (shipped, 2026-08-12), Shipped: built exactly per Design, one real bug caught on the live run, Status, Why this one, and why now

### Community 61 - "MTG Deck Builder - Architecture"
Cohesion: 0.29
Nodes (6): 1. Overview, 2. Directory Structure, 3. API, 4. What's not built yet, Architecture Diagram, MTG Deck Builder - Architecture

### Community 62 - "Phase 1 — AI Deck Advisor (done, 2026-07-26)"
Cohesion: 0.29
Nodes (7): Concrete steps, Ground truth this plan is built on, Key design decision: tools stay stateless, deck context goes in the prompt, Phase 1 — AI Deck Advisor (done, 2026-07-26), Shipped: as designed, one perf caveat found in manual testing, Verify, Why this one, and why now

### Community 63 - "Phase 4 — Scryfall bulk-data ingestion pipeline (partially done, 2026-07-27)"
Cohesion: 0.29
Nodes (7): Design, Interview outcome (resolved before writing code, per-phase process), Live-verified against the real stack (2026-08-04): one real bug caught, since fixed, Phase 4 — Scryfall bulk-data ingestion pipeline (partially done, 2026-07-27), Shipped: ingestion + tool wiring done, scheduling deliberately not, Verify (once built), Why this one, and why now

### Community 64 - "env.py"
Cohesion: 0.40
Nodes (5): do_run_migrations(), Run migrations in 'offline' mode. This configures the context with just a URL…, Run migrations in 'online' mode. In this scenario we need to create an Engine…, run_migrations_offline(), run_migrations_online()

### Community 65 - "card.py"
Cohesion: 0.18
Nodes (13): get_card(), local_search_cards(), AsyncSession, get, Maps a raw Scryfall `/cards/search` result onto the same shape a local-cache…, Search for cards using Scryfall., Search cards by name against the local, bulk-ingested Card table (see…, _scryfall_data_to_public() (+5 more)

### Community 66 - "test_create_user"
Cohesion: 0.47
Nodes (5): AsyncClient, asyncio, AsyncSession, test_create_user(), test_read_user_me()

### Community 67 - "mtg-ux.md"
Cohesion: 0.33
Nodes (5): Before anything else, Output, Practices, Scope, Standards

### Community 68 - "deck_builder — Plan"
Cohesion: 0.33
Nodes (4): deck_builder — Plan, Deferred (explicit choice, not an oversight), Next up, Status

### Community 69 - "Phase 2 — Deck Import (done, 2026-07-08)"
Cohesion: 0.33
Nodes (6): Bug found post-ship: rate limit crash on real decklists, Concrete steps, Ground truth this plan is built on, Interview outcome (decided before writing code, per-phase process going forward), Phase 2 — Deck Import (done, 2026-07-08), Verify

### Community 70 - "P4 — Collapse the single-member uv workspace (found mid-cleanup, not in original scope)"
Cohesion: 0.33
Nodes (6): P4 — Collapse the single-member uv workspace (found mid-cleanup, not in original scope), [x] Consolidate duplicate `.env.example`, [x] Fix `bin/dev.sh`, [x] Make `backend/` a fully standalone uv project, [x] Rewrite `backend/Dockerfile` and `docker-compose.yml` for a scoped build context, [x] Strip root `pyproject.toml` to editor-only config

### Community 71 - "mtg-ai-engineer.md"
Cohesion: 0.40
Nodes (4): Before anything else, Conventions, Output, Practices

### Community 72 - "mtg-architect.md"
Cohesion: 0.40
Nodes (4): Before anything else, How this project actually makes decisions, Output, Scope

### Community 73 - "mtg-backend.md"
Cohesion: 0.40
Nodes (4): Before anything else, Output, Practices, Stack and conventions (see CLAUDE.md for the full, current version)

### Community 74 - "mtg-devops.md"
Cohesion: 0.40
Nodes (4): Before anything else, Conventions, Output, Practices

### Community 75 - "mtg-em.md"
Cohesion: 0.40
Nodes (4): Before anything else, Output, What you actually do, What you don't do

### Community 76 - "mtg-frontend.md"
Cohesion: 0.40
Nodes (4): Before anything else, Output, Practices, Stack and conventions

### Community 77 - "mtg-integrations.md"
Cohesion: 0.40
Nodes (4): Before anything else, Google Auth — read this before touching it, Output, Scryfall

### Community 78 - "mtg-maths.md"
Cohesion: 0.40
Nodes (4): Before anything else, Output, Practices, Standards for any metric you touch or add

### Community 79 - "mtg-qa.md"
Cohesion: 0.40
Nodes (4): Before anything else, Output, Practices, Standards

### Community 80 - "Phase 11 — De-genericize the rest of the app (item 4 of docs/UI_DEGENERIC_DESIGN.md) (shipped, 2026-08-23)"
Cohesion: 0.40
Nodes (5): Concrete steps (as implemented), Ground truth this plan is built on, Phase 11 — De-genericize the rest of the app (item 4 of docs/UI_DEGENERIC_DESIGN.md) (shipped, 2026-08-23), Verify, Why this one, and why now

### Community 81 - "Deck"
Cohesion: 0.19
Nodes (15): _build_deck_context(), _build_primer_context(), Deck, Deck, _calculate_color_needs(), _calculate_draw_odds(), calculate_stats(), Any (+7 more)

### Community 82 - "describe_tag"
Cohesion: 0.18
Nodes (8): _build_describe_context(), describe_tag(), Tag, Invokes tag_describer_agent to generate a 1-2 sentence description for a…, Manual, rerunnable seed script for the initial ~28 thematic tags (same "run by…, run_ingestion(), asyncio, test_describe_tag_invokes_agent_and_returns_stripped_text()

### Community 83 - "labels.py"
Cohesion: 0.21
Nodes (10): list_categories(), AsyncSession, get, All 9 fixed categories, ordered by display_order. This is the only category…, Category, SQLModel, One of the 9 fixed functional-category buckets categorize_card classifies into…, AsyncClient (+2 more)

### Community 100 - "types.py"
Cohesion: 0.15
Nodes (8): ABC, Any, Abstract base class for vector database operations., Inserts or updates chunks in the vector store., Searches for chunks semantically similar to the query., Deletes chunks by their IDs., VectorStore, Category-fallback classification: embeds each of the 9 fixed Category…

### Community 102 - "ProcessedChunk"
Cohesion: 0.20
Nodes (7): ProcessedChunk, BaseModel, Represents a fully processed chunk of text ready for embedding/indexing., Generates embeddings for a list of chunks and returns them (modified in-place…, MockEmbedder, Any, test_processed_chunk_creation()

### Community 117 - "ChromaVectorStore"
Cohesion: 0.20
Nodes (7): ChromaVectorStore, Any, ChromaDB implementation., Searches the vector store., Settings, test_upsert_skips_chunks_without_embeddings(), BaseSettings

### Community 118 - "propose_tag"
Cohesion: 0.25
Nodes (9): get_tag_cards(), list_tags(), propose_tag(), AsyncSession, get, post, User, Cards matching a tag: join CardTheme -> Card, deduped to one representative… (+1 more)

### Community 120 - "logging.py"
Cohesion: 0.25
Nodes (5): Configures and returns a logger with a standard format., setup_logging(), init(), main(), Logger

### Community 121 - "Phases 12-19 — Pricing, categories, AI features, tags (built 2026-09-12 to 2026-09-13)"
Cohesion: 0.22
Nodes (9): Phase 12 — Card search fix, Phase 13 — Prices and buy links, Phase 14 — Functional categories, Phase 15 — Format staples (parked), Phase 16 — Collection-aware advisor, Phase 17 — Deck primer, Phase 18 — Rules judge in Practice Mode, Phase 19 — Thematic tags and category fallback (+1 more)

### Community 122 - "routes/tags.py"
Cohesion: 0.46
Nodes (6): BaseModel, A card matched to a tag, shaped like app/models/deck.py's ScryfallCardPublic…, TagCardPublic, TagProposeRequest, TagProposeResponse, TagPublic

### Community 127 - "Tag"
Cohesion: 0.19
Nodes (17): classify_tag(), _mtg_cards_store(), AsyncSession, Tag, A fresh connection per call, matching this codebase's tool convention (own…, Embeds and upserts this tag's description into the 'theme_seeds' Chroma…, Query mtg_cards (the existing card-embedding collection) for the k nearest…, _theme_seeds_store() (+9 more)

### Community 142 - "test_legalities.py"
Cohesion: 0.33
Nodes (6): mock_scryfall(), mock_scryfall_response(), AsyncClient, asyncio, fixture, test_legalities_sync()

### Community 143 - "test_tags.py"
Cohesion: 0.57
Nodes (6): AsyncClient, asyncio, test_get_tag_cards_orders_by_distance(), test_list_tags_returns_all(), test_propose_tag_creates_new_tag(), test_propose_tag_idempotent_for_existing_name()

### Community 144 - "WebSource"
Cohesion: 0.40
Nodes (3): Downloads content from a web URL., Downloads the rules text., WebSource

### Community 146 - "P3 — Housekeeping"
Cohesion: 0.40
Nodes (5): P3 — Housekeeping, [x] Clean up loose root-level clutter, [x] Delete fully-merged stale branches, [x] Remove `references/` from git tracking, [x] Stop committing `graphify-out/` generated artifacts

### Community 147 - "check.sh"
Cohesion: 0.83
Nodes (3): backend(), frontend(), check.sh script

### Community 148 - "Run the app"
Cohesion: 0.50
Nodes (3): Data, Rules, Run the app

## Knowledge Gaps
- **417 isolated node(s):** `ruff-check.sh script`, `config:base`, `packageRules`, `prHourlyLimit`, `timezone` (+412 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Card` connect `Card` to `ScryfallService`, `test_goldfish_actions.py`, `routes/goldfish.py`, `decks.py`, `User`, `routes/collection.py`, `add_to_collection`, `test_tags.py`, `test_scryfall_ingestion.py`, `config.py`, `test_ai.py`, `test_decks.py`, `import_deck`, `card.py`, `Deck`, `labels.py`, `types.py`, `propose_tag`, `routes/tags.py`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `User` connect `User` to `ScryfallService`, `test_goldfish_actions.py`, `routes/goldfish.py`, `decks.py`, `test_goldfish.py`, `test_goldfish_analytics.py`, `import_deck`, `routes/collection.py`, `add_to_collection`, `test_legalities.py`, `routes/ai.py`, `config.py`, `labels.py`, `propose_tag`, `test_deck_import.py`, `test_ai.py`, `routes/tags.py`, `test_decks.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Why does `ProcessedChunk` connect `ProcessedChunk` to `PipelineContext`, `EmbeddingModel`, `types.py`, `Card`, `test_rules_ingestion.py`, `ChromaVectorStore`, `Tag`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 49 inferred relationships involving `Card` (e.g. with `_chunk_for_card()` and `embed_and_upsert()`) actually correct?**
  _`Card` has 49 INFERRED edges - model-reasoned connections that need verification._
- **Are the 56 inferred relationships involving `User` (e.g. with `generate_primer()` and `suggest_cards()`) actually correct?**
  _`User` has 56 INFERRED edges - model-reasoned connections that need verification._
- **Are the 16 inferred relationships involving `ProcessedChunk` (e.g. with `SectionParser` and `MtgGlossaryParser`) actually correct?**
  _`ProcessedChunk` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `PipelineContext` (e.g. with `SectionParser` and `MtgGlossaryParser`) actually correct?**
  _`PipelineContext` has 15 INFERRED edges - model-reasoned connections that need verification._