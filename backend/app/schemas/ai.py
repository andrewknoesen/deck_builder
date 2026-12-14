from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    context_cards: list[str] | None = []


class ChatResponse(BaseModel):
    response: str


class SuggestCardRequest(BaseModel):
    deck_id: int
    query: str


class SuggestCardResponse(BaseModel):
    response: str


class PrimerRequest(BaseModel):
    deck_id: int


class PrimerResponse(BaseModel):
    response: str
