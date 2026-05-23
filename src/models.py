from pydantic import BaseModel

class Parameters(BaseModel):
    city: str | None = None
    expression: str | None = None
    currencyCode: str | None = None
    reviewText: str | None = None

class RouterOutput(BaseModel):
    intent: str
    parameters: Parameters
    confidence: float