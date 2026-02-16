from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pickle

from ml.optimize import optimize
from evaluation import baseline

app = FastAPI(title = "Credit Limit Optimizer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # fine for local demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("models/model.pkl", "rb") as f:
    model = pickle.load(f)

with open("models/scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("models/imputer.pkl", "rb") as f:
    imputer = pickle.load(f)

# root api endpoint
@app.get("/")
def root():
    return "Home bruh"

# test api endpoint
@app.get("/health")
def health():
    return {"status":"ok"}
