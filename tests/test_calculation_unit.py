import pytest
from pydantic import ValidationError

from calculation_factory import CalculationFactory, CalculationType
from schemas import CalculationCreate


@pytest.mark.parametrize(
    ("calc_type", "a", "b", "expected"),
    [
        (CalculationType.ADD, 2, 3, 5),
        (CalculationType.SUB, 10, 4, 6),
        (CalculationType.MULTIPLY, 3, 5, 15),
        (CalculationType.DIVIDE, 20, 4, 5),
    ],
)
def test_factory_operations(calc_type, a, b, expected):
    op = CalculationFactory.create(calc_type)
    assert op.compute(a, b) == expected


def test_factory_divide_by_zero():
    op = CalculationFactory.create(CalculationType.DIVIDE)
    with pytest.raises(ValueError):
        op.compute(10, 0)


def test_calculation_create_valid():
    item = CalculationCreate(a=6, b=2, type=CalculationType.DIVIDE, user_id=1)
    assert item.result_type if hasattr(item, "result_type") else item.type == CalculationType.DIVIDE


def test_calculation_create_rejects_zero_divisor():
    with pytest.raises(ValidationError):
        CalculationCreate(a=6, b=0, type=CalculationType.DIVIDE)


def test_calculation_create_rejects_invalid_type():
    with pytest.raises(ValidationError):
        CalculationCreate(a=6, b=2, type="Mod")