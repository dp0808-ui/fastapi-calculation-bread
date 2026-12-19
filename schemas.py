from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from calculation_factory import CalculationType

OperationType = Literal["add", "subtract", "multiply", "divide"]


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    created_at: datetime


class CalculationCreate(BaseModel):
    operation: OperationType
    operands: list[float] = Field(..., min_length=2)
    user_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def normalize_legacy_fields(cls, data):
        if isinstance(data, dict):
            data = dict(data)
            if "operands" not in data and "a" in data and "b" in data:
                data["operands"] = [data["a"], data["b"]]
            if "operation" not in data and "type" in data:
                raw_type = getattr(data["type"], "value", data["type"])
                key = str(raw_type).strip().lower()
                mapping = {
                    "add": "add",
                    "sub": "subtract",
                    "subtract": "subtract",
                    "multiply": "multiply",
                    "mul": "multiply",
                    "divide": "divide",
                    "div": "divide",
                }
                if key in mapping:
                    data["operation"] = mapping[key]
        return data

    @field_validator("operands")
    @classmethod
    def validate_operands(cls, values: list[float]) -> list[float]:
        if len(values) < 2:
            raise ValueError("At least two operands are required.")
        return values


    @model_validator(mode="after")
    def validate_nonzero_divisor(self):
        if self.operation == "divide" and any(operand == 0 for operand in self.operands[1:]):
            raise ValueError("Cannot divide by zero.")
        return self

    @property
    def a(self) -> float:
        return self.operands[0]

    @property
    def b(self) -> float:
        return self.operands[1]

    @property
    def type(self) -> CalculationType:
        reverse_map = {
            "add": CalculationType.ADD,
            "subtract": getattr(CalculationType, "SUB", None) or CalculationType.SUBTRACT,
            "multiply": CalculationType.MULTIPLY,
            "divide": CalculationType.DIVIDE,
        }
        return reverse_map[self.operation]


class CalculationUpdate(BaseModel):
    operation: Optional[OperationType] = None
    operands: Optional[list[float]] = Field(default=None, min_length=2)


class CalculationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    operation: OperationType
    operands: list[float]
    result: float


class CalculationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class UserAuthRequest(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    message: Optional[str] = None

