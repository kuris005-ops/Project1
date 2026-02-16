import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pickle
from pydantic import BaseModel, Field
from typing import Optional
from ml.optimize import optimize
from evaluation import baseline

app = FastAPI(title = "Credit Limit Optimizer")

class User(BaseModel):
    age: int
    DebtRatio: float
    RevolvingUtilizationOfUnsecuredLines: float
    MonthlyIncome: Optional[float] = None
    NumberOfTimes90DaysLate: int
    NumberRealEstateLoansOrLines: int
    NumberOfDependents: Optional[float] = None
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


# result endpoint (provides results for a user based on model)
@app.post("/result")
def result(user: User):
    customer = user.model_dump(by_alias=True)
    opt = optimize(customer, MODEL, SCALER, IMPUTER)
    base_limit = baseline(customer)

    pd = float(opt["pd"])

    return {
        "pd": pd,
        "decision": opt["decision"],
        "recommended_limit": opt["recommended_limit"],
        "baseline_limit": base_limit,
        "expected_profit": opt["expected_profit"],
        "utilization": opt["utilization"],
        "profit-curve": opt["profit-curve"]
    }

@app.get("/statistics")
def statistics():
    with open("models/portfolio_results.json", "r") as f:
        return json.load(f)

# test api endpoint
@app.get("/health")
def health():
    return {"status":"ok"}
