from pydantic import BaseModel


class LLMResponse(BaseModel):
    model: str
    response: str
