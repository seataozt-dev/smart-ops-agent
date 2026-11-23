"""APIの入出力"""

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    previous_order_id: str | None = Field(
        default=None,
        pattern=r"^ORD-[0-9]{3}$",
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("質問を入力してください。")
        return value

class RuleSource(BaseModel):
    id: str
    source: str
    section: str
    text: str
    score: float

class ToolRecord(BaseModel):
    name: str

    order_id: str | None = None

    status: str

    sources: list[RuleSource] = Field(default_factory=list)

class ChatResponse(BaseModel):
    answer: str
    previous_order_id: str | None = None
    tool_calls: list[ToolRecord] = Field(default_factory=list)
