# Credit Limit Optimizer
ML system that optimizes credit limits for profit. **39% improvement** over baseline with **2.3% loss rate**.

## Results

- 39% more profit per customer ($257 → $356)
- 2.3% portfolio loss rate
- Tested on 30,000 customers
- 0.84 AUC

## Setup

1. Download GiveMeSomeCredit-training.csv dataset from [Kaggle] and put in `data/` folder
2. Train model: `python train.py`
3. Start API: `uvicorn app.main:app --reload`
4. Open `web/index.html`

## How It Works

1. **Model** - Predicts default risk (0.84 AUC)
2. **Optimize** - Finds credit limit that maximizes profit
3. **Risk Controls** - 3.5x risk buffer for safety/uncertainty

## Tech

Python • FastAPI • scikit-learn • Tailwind

## Files

- `ml/train.py` - Train model
- `evaluation.py` - Run evaluation
- `app/main.py` - FastAPI app
- `ml/optimize.py` - Credit limit optimization
- `web/index.html` - Web UI
- `web/script.js` - Web UI

---

Built by Vishnu Kuriseti