from abc import ABC, abstractmethod
from enum import Enum


class CalculationType(str, Enum):
    ADD = "Add"
    SUB = "Sub"
    MULTIPLY = "Multiply"
    DIVIDE = "Divide"


class Operation(ABC):
    @abstractmethod
    def compute(self, a: float, b: float) -> float:
        raise NotImplementedError


class AddOperation(Operation):
    def compute(self, a: float, b: float) -> float:
        return a + b


class SubOperation(Operation):
    def compute(self, a: float, b: float) -> float:
        return a - b


class MultiplyOperation(Operation):
    def compute(self, a: float, b: float) -> float:
        return a * b


class DivideOperation(Operation):
    def compute(self, a: float, b: float) -> float:
        if b == 0:
            raise ValueError("Cannot divide by zero.")
        return a / b


class CalculationFactory:
    _operations: dict[CalculationType, type[Operation]] = {
        CalculationType.ADD: AddOperation,
        CalculationType.SUB: SubOperation,
        CalculationType.MULTIPLY: MultiplyOperation,
        CalculationType.DIVIDE: DivideOperation,
    }

    @classmethod
    def create(cls, calc_type: CalculationType) -> Operation:
        try:
            operation_cls = cls._operations[calc_type]
        except KeyError as exc:
            raise ValueError(f"Unsupported calculation type: {calc_type}") from exc
        return operation_cls()