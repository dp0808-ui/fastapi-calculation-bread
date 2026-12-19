from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Calculation, User
from schemas import CalculationCreate, CalculationResponse, CalculationUpdate

router = APIRouter(prefix="/calculations", tags=["calculations"])


def compute_result(operation: str, operands: list[float]) -> float:
    if len(operands) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least two operands are required.",
        )

    total = operands[0]
    for value in operands[1:]:
        if operation == "add":
            total += value
        elif operation == "subtract":
            total -= value
        elif operation == "multiply":
            total *= value
        elif operation == "divide":
            if value == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Division by zero is not allowed.",
                )
            total /= value
    return float(total)


def get_user_calculation_or_404(
    calc_id: int, db: Session, current_user: User
) -> Calculation:
    calc = db.query(Calculation).filter(Calculation.id == calc_id).first()
    if not calc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found.",
        )
    if calc.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this calculation.",
        )
    return calc


@router.get("", response_model=list[CalculationResponse])
def browse_calculations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Calculation)
        .filter(Calculation.user_id == current_user.id)
        .order_by(Calculation.id.desc())
        .all()
    )


@router.post("", response_model=CalculationResponse, status_code=status.HTTP_201_CREATED)
def add_calculation(
    payload: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = compute_result(payload.operation, payload.operands)
    calc = Calculation(
        user_id=current_user.id,
        a=float(payload.operands[0]),
        b=float(payload.operands[1]),
        type=payload.operation,
        result=result,
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc


@router.get("/{calc_id}", response_model=CalculationResponse)
def read_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_calculation_or_404(calc_id, db, current_user)


@router.put("/{calc_id}", response_model=CalculationResponse)
def edit_calculation(
    calc_id: int,
    payload: CalculationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calc = get_user_calculation_or_404(calc_id, db, current_user)
    operation = payload.operation if payload.operation is not None else calc.type
    operands = payload.operands if payload.operands is not None else [calc.a, calc.b]
    result = compute_result(operation, operands)
    calc.type = operation
    calc.a = float(operands[0])
    calc.b = float(operands[1])

    calc.result = result
    db.commit()
    db.refresh(calc)
    return calc


@router.delete("/{calc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calc = get_user_calculation_or_404(calc_id, db, current_user)
    db.delete(calc)
    db.commit()
    return None
