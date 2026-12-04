from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        max_length=1000,
        description="User's banking question"
    )


class Source(BaseModel):
    document: str
    page: int | str


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]