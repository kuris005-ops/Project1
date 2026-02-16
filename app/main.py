import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pickle
from pydantic import BaseModel, Field

from ml.optimize import optimize
from evaluation import baseline

app = FastAPI(title = "Credit Limit Optimizer")

class User(BaseModel):
    age: int
    DebtRatio: float
    RevolvingUtilizationOfUnsecuredLines: float
    MonthlyIncome: int
    NumberOfTimes90DaysLate: int
    NUmberRealEstateLoansOrLines: int
    NumberofDependents: float
    NumberOfOpenCreditLinesAndLoans: int
    NumberOfTime30_59DaysPastDueNotWorse: int = Field(alias="NumberOfTime30-59DaysPastDueNotWorse")
    NumberOfTime60_89DaysPastDueNotWorse: int = Field(alias="NumberOfTime60-89DaysPastDueNotWorse")
    class Config:
        allow_population_by_field_name = True

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("models/model.pkl", "rb") as f:
    MODEL = pickle.load(f)

with open("models/scaler.pkl", "rb") as f:
    SCALER = pickle.load(f)

with open("models/imputer.pkl", "rb") as f:
    IMPUTER = pickle.load(f)

REQUIRED_KEYS = [
    "RevolvingUtilizationOfUnsecuredLines",
    "age",
    "NumberOfTime30-59DaysPastDueNotWorse",
    "DebtRatio",
    "MonthlyIncome",
    "NumberOfOpenCreditLinesAndLoans",
    "NumberOfTimes90DaysLate",
    "NumberRealEstateLoansOrLines",
    "NumberOfTime60-89DaysPastDueNotWorse",
    "NumberOfDependents",]

# result endpoint (provides results for a user based on model)
@app.get("/result")
def result(user: User):
    customer = user.model_dump()
    result = optimize(customer, MODEL, SCALER, IMPUTER)
    base_limit = baseline(customer)

    pd = float(result["pd"])

    return {
        "pd": pd,
        "decision": result["decision"],
        "recommended_limit": result["recommended_limit"],
        "baseline_limit": base_limit,
        "expected_profit": result["expected_profit"],
        "utilization": result["utilization"]
    }

@app.get("/eval")
def eval():
    with open("models/portfolio_results.json", "r") as f:
        return json.load(f)

# test api endpoint
@app.get("/health")
def health():
    return {"status":"ok"}
