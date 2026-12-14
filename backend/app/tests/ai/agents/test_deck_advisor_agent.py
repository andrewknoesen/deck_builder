from app.ai.agents.deck_advisor.deck_advisor_agent import PROMPT, deck_advisor_agent
from app.ai.tools.cards import search_cards, search_cards_semantic
from app.ai.tools.collection import search_owned_cards, search_owned_cards_semantic


def test_deck_advisor_agent_registers_all_search_tools() -> None:
    # Phase 5 added search_cards_semantic alongside the original search_cards;
    # Phase 16 added the owned-collection variants -- the agent should combine
    # all four, not swap one set for the other.
    assert deck_advisor_agent.tools == [
        search_cards,
        search_cards_semantic,
        search_owned_cards,
        search_owned_cards_semantic,
    ]


def test_prompt_instructs_verifying_semantic_hits_before_citing() -> None:
    assert "search_cards_semantic" in PROMPT
    assert "verify" in PROMPT.lower()


def test_prompt_instructs_checking_owned_cards_first_for_cost_sensitive_requests() -> (
    None
):
    assert "search_owned_cards" in PROMPT
    assert "budget" in PROMPT.lower()
