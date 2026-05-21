from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=4000)


class SourceSnippet(BaseModel):
    title: str
    excerpt: str


class ChatResponse(BaseModel):
    verdict: str
    confidence: str
    answer: str
    reasons: list[str]
    recommended_actions: list[str]
    sources: list[SourceSnippet]
