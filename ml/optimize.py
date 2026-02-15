import pandas as pd_
import numpy as np
from ml.train import clean_outliers, new_features

def optimize(cust_feats, model, scaler, imputer, apr = 0.2, lgd = 0.85, horizon=1.0):
    df = pd_.DataFrame([cust_feats])
    df = clean_outliers(df)
    df = new_features(df)

    feature_cols = ["RevolvingUtilizationOfUnsecuredLines","age","NumberOfTime30-59DaysPastDueNotWorse","DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate","NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents", "TotalTimesPastDue", "HasSeriousPastDue", "HighUtilization"]
    X = df[feature_cols].to_numpy()
    X = imputer.transform(X)
    X = scaler.transform(X)

    pd = model.predict_proba(X)[0][1]

    util = min(cust_feats.get("RevolvingUtilizationOfUnsecuredLines", 0.3), 0.9)
    if util < 0.05:
        util = 0.3
    cand_limits = range(500,10001,500)
    profit_curve = []
    best_limit = 500
    best_profit = -float('inf')
    for limit in cand_limits:
        avg_balance = util*limit
        revenue = (1-pd)*(apr*horizon*avg_balance)

        loss = pd*(lgd *avg_balance)
        profit = revenue-loss
        profit_curve.append({"limit": int(limit), "profit": round(profit,2)})

        if profit > best_profit:
            best_profit = profit
            best_limit = int(limit)
    if pd>0.5:
        best_limit = min(best_limit,1000)

    if best_profit < 0:
        return {
            "recommended_limit": 0,
            "decision": "DECLINE",
            "reason": "Expected profit negative at all limits",
            "expected_profit": round(best_profit, 2),
            "pd": round(pd, 4),
            "utilization": round(util, 2),
            "profit_curve": profit_curve}
    
    return{"recommended_limit": best_limit,
           "expected_profit": round(best_profit,2),
           "pd": round(pd,4),
           "utilization":round(util,2),
           "profit_curve":profit_curve}


def test():
    import pickle
    model = pickle.load(open('models/model.pkl', 'rb'))
    scaler = pickle.load(open('models/scaler.pkl', 'rb'))
    imputer = pickle.load(open('models/imputer.pkl', 'rb'))

    # Test 1: Low Risk customer
    print("-" * 50)
    print("Test 1: Low Risk")
    print("-" * 50)
    low_risk = {
        'age': 35,
        'MonthlyIncome': 5000,
        'RevolvingUtilizationOfUnsecuredLines': 0.4,
        'DebtRatio': 0.3,
        'NumberOfTime30-59DaysPastDueNotWorse': 0,
        'NumberOfTimes90DaysLate': 0,
        'NumberOfTime60-89DaysPastDueNotWorse': 0,
        'NumberOfOpenCreditLinesAndLoans': 8,
        'NumberRealEstateLoansOrLines': 1,
        'NumberOfDependents': 2}
    
    result = optimize(low_risk, model, scaler, imputer)
    print("Recommended Limit:", result['recommended_limit'])
    print("Expected Profit:", result['expected_profit'])
    print("Default Probability:", result['pd'])
    
    # Test 2: High Risk customer
    print("\n" + "-" * 50)
    print("Test 2: High Risk")
    print("-" * 50)
    high_risk = {
        'age': 25,
        'MonthlyIncome': 2000,
        'RevolvingUtilizationOfUnsecuredLines': 0.95,  
        'DebtRatio': 2.5,  
        'NumberOfTime30-59DaysPastDueNotWorse': 5,
        'NumberOfTimes90DaysLate': 3,  
        'NumberOfTime60-89DaysPastDueNotWorse': 2,
        'NumberOfOpenCreditLinesAndLoans': 15,
        'NumberRealEstateLoansOrLines': 0,
        'NumberOfDependents': 3}
    result = optimize(high_risk, model, scaler, imputer)
    print("Recommended Limit:", result['recommended_limit'])
    print("Expected Profit:", result['expected_profit'])
    print("Default Probability:", result['pd'])

#test()
