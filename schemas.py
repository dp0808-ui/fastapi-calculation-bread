from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

OperationType = Literal["add", "subtract", "multiply", "divide"]


class CalculationCreate(BaseModel):
    operation: OperationType
    operands: list[float] = Field(..., min_length=2)

    @field_validator("operands")
    @classmethod
    def validate_operands(cls, values: list[float]) -> list[float]:
        if len(values) < 2:
            raise ValueError("At least two operands are required.")
        return values


class CalculationUpdate(BaseModel):
    operation: Optional[OperationType] = None
    operands: Optional[list[float]] = Field(default=None, min_length=2)


class CalculationResponse(BaseModel):
    id: int
    user_id: int
    operation: OperationType
    operands: list[float]
    result: float

    model_config = {"from_attributes": True}
