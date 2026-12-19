from typing import Literal, Optional
OperationType = Literal["add", "subtract", "multiply", "divide"]

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from calculation_factory import CalculationType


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

    @property
    def a(self) -> float:
        return self.operands[0]

    @property
    def b(self) -> float:
        return self.operands[1]

    @property
    def type(self) -> str:
        return self.operation
class CalculationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    a: float
    b: float
    type: CalculationType
    result: float
    user_id: int | None = None
    created_at: datetime
from pydantic import BaseModel, EmailStr
from calculation_factory import CalculationType


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    message: str
    user_id: int
    username: str
    email: EmailStr


class CalculationUpdate(BaseModel):
    a: float | None = None
    b: float | None = None
    type: CalculationType | None = None

class UserAuthRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    message: str = "Authentication successful"


from pydantic import BaseModel, Field, field_validator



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
