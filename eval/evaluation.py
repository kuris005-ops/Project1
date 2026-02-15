import pandas as pd
import numpy as np
import pickle
import sys

def calc_true_profit(limit, actual_def, util = 0.3, apr = 0.2, lgd= 0.85):
    avg_bal = util*limit
    if actual_def:
        profit = -lgd*avg_bal
    else:
        profit = apr * avg_bal
    return profit

# simple baseline based on debt-income ratio to compare our model to
def baseline(cust_data):
    income = cust_data.get("MonthlyIncome", 3000)
    debt_ratio = cust_data.get("DebtRation", 0.3)
    if debt_ratio < 0.3:
        limit = income*2.5
    elif debt_ratio <0.5:
        limit = income *1.5
    else:
        limit = income*0.8
    return int(max(500, min(limit,10000)))


