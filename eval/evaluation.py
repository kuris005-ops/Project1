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

