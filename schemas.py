from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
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
    a: float
    b: float
    type: CalculationType
    user_id: int | None = None

    @model_validator(mode="after")
    def validate_division(self) -> "CalculationCreate":
        if self.type == CalculationType.DIVIDE and self.b == 0:
            raise ValueError("Division by zero is not allowed.")
        return self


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
