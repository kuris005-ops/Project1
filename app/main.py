from fastapi import FastAPI

app = FastAPI(title = "Credit Limit Optimizer")

# root api endpoint
@app.get("/")
def root():
    return "Home bruh"

# test api endpoint
@app.get("/health")
def health():
    return {"status":"ok"}
