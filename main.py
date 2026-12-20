from fastapi.responses import FileResponse
from routers.profile import router as profile_router
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query

from calculation_factory import CalculationFactory, CalculationType
from database import engine
from models import Base
from routers import calculations, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="FastAPI Calculator", lifespan=lifespan)
app.include_router(users.router)
app.include_router(calculations.router)


@app.get("/")
def read_root():
    return {"message": "FastAPI Calculator App", "status": "ok"}


@app.get("/calculate")
def calculate(op: str = Query(...), a: float = Query(...), b: float = Query(...)):
    mapping = {
        "add": CalculationType.ADD,
        "subtract": CalculationType.SUB,
        "sub": CalculationType.SUB,
        "multiply": CalculationType.MULTIPLY,
        "divide": CalculationType.DIVIDE,
    }
    calc_type = mapping.get(op.lower())
    if not calc_type:
        raise HTTPException(status_code=400, detail="Unsupported operation")
    if calc_type == CalculationType.DIVIDE and b == 0:
        raise HTTPException(status_code=400, detail="Cannot divide by zero")
    result = CalculationFactory.create(calc_type).compute(a, b)
    return {"result": result}


from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/register", include_in_schema=False)
def register_page():
    return FileResponse(STATIC_DIR / "register.html")

@app.get("/login", include_in_schema=False)
def login_page():
    return FileResponse(STATIC_DIR / "login.html")


@app.get("/calculations-ui", include_in_schema=False)
def calculations_page():
    return FileResponse(STATIC_DIR / "calculations.html")

app.include_router(profile_router)

@app.get("/profile-ui")
def profile_ui():
    return FileResponse("static/profile.html")
