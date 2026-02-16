import pandas as pd
import numpy as np
import pickle
from ml.optimize import optimize
from ml.train import clean_outliers, new_features
from sklearn.model_selection import train_test_split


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
    debt_ratio = cust_data.get("DebtRatio", 0.3)
    late_30 = cust_data.get("NumberOfTime30-59DaysPastDueNotWorse", 0)
    late_90 = cust_data.get("NumberOfTimes90DaysLate", 0)
    if debt_ratio < 0.3:
        limit = income*2.5
    elif debt_ratio <0.5:
        limit = income *1.5
    else:
        limit = income*0.8
    if late_90 > 0:
        limit = limit * 0.3
    elif late_30 > 3:
        limit = limit * 0.6
    return int(max(500, min(limit,10000)))

def eval():
    print("Credit Limit Strategy Evaluation")
    print("-"*70)
    print("Load Data")
    df = pd.read_csv("data/GiveMeSomeCredit-training.csv")
    df = clean_outliers(df)
    df = new_features(df)
    X = df[["RevolvingUtilizationOfUnsecuredLines","age","NumberOfTime30-59DaysPastDueNotWorse","DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate","NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents", "TotalTimesPastDue", "HasSeriousPastDue", "HighUtilization"]]
    y = df["SeriousDlqin2yrs"]

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size = 0.2, stratify=y,random_state=67)
    print(f"Test set size: {len(X_test):,} customers")
    print(f"Default rate: {y_test.mean():.2%}")
    print("-" *70)

    print("Load model")
    model = pickle.load(open('models/model.pkl', 'rb'))
    scaler = pickle.load(open('models/scaler.pkl', 'rb'))
    imputer = pickle.load(open('models/imputer.pkl', 'rb'))

    print("Starting Strategy Evaluation")
    baseline_profits = []
    optimized_profits = []
    baseline_limits = []
    optimized_limits = []

    for i in range(len(X_test)):
        if i % 100 ==0:
            print(f"Processing customer {i}/{len(X_test)}")
        cust_data = X_test.iloc[i].to_dict()
        true_default = y_test.iloc[i]

        util = cust_data.get("RevolvingUtilizationOfUnsecuredLines",0.3)
        if util < 0.05 or util>1:
            util = 0.3
        
        # Baseline strat
        baseline_limit = baseline(cust_data)
        baseline_limits.append(baseline_limit)
        baseline_profits.append(calc_true_profit(baseline_limit, true_default,util))

        # Our Model Strat
        result = optimize(cust_data, model,scaler,imputer)
        optimized_limit = result["recommended_limit"]
        optimized_limits.append(optimized_limit)
        optimized_profits.append(calc_true_profit(optimized_limit, true_default, util))
    
    # After the loop, before printing results:
    print("\n🔍 DEBUG INFO:")

    # Check default rates by strategy
    baseline_defaults = [y_test.iloc[i] for i in range(len(X_test))]
    default_rate = sum(baseline_defaults) / len(baseline_defaults)
    print(f"Actual default rate in sample: {default_rate:.2%}")

    # Compare limits for defaulters vs non-defaulters
    defaulters_baseline_limits = [baseline_limits[i] for i in range(len(X_test)) if y_test.iloc[i] == 1]
    non_defaulters_baseline_limits = [baseline_limits[i] for i in range(len(X_test)) if y_test.iloc[i] == 0]

    defaulters_optimized_limits = [optimized_limits[i] for i in range(len(X_test)) if y_test.iloc[i] == 1]
    non_defaulters_optimized_limits = [optimized_limits[i] for i in range(len(X_test)) if y_test.iloc[i] == 0]

    print(f"\nBASELINE:")
    print(f"  Defaulters got avg limit: ${np.mean(defaulters_baseline_limits):,.0f}")
    print(f"  Non-defaulters got avg limit: ${np.mean(non_defaulters_baseline_limits):,.0f}")

    print(f"\nOPTIMIZED:")
    print(f"  Defaulters got avg limit: ${np.mean(defaulters_optimized_limits):,.0f}")
    print(f"  Non-defaulters got avg limit: ${np.mean(non_defaulters_optimized_limits):,.0f}")

    print(f"\nKEY INSIGHT:")
    baseline_diff = np.mean(non_defaulters_baseline_limits) - np.mean(defaulters_baseline_limits)
    optimized_diff = np.mean(non_defaulters_optimized_limits) - np.mean(defaulters_optimized_limits)
    print(f"  Baseline separation: ${baseline_diff:,.0f}")
    print(f"  Optimized separation: ${optimized_diff:,.0f}")

    print("-"*70)
    print("Results")
    print("-" * 70)

    baseline_mean =np.mean(baseline_profits)
    optimized_mean =np.mean(optimized_profits)
    improvement = ((optimized_mean-baseline_mean)/abs(baseline_mean)) * 100
    
    baseline_total =np.sum(baseline_profits)
    optimized_total =np.sum(optimized_profits)

    print(f"\nBaseline Strategy (Debt-to-Income Rule):")
    print(f"Average profit per customer: ${baseline_mean:.2f}")
    print(f"Total profit: ${baseline_total:,.2f}")
    print(f"Average limit: ${np.mean(baseline_limits):,.0f}")
    
    print(f"\nOptimized Strategy (ML + Profit Optimization):")
    print(f"Average profit per customer: ${optimized_mean:.2f}")
    print(f"Total profit: ${optimized_total:,.2f}")
    print(f"Average limit: ${np.mean(optimized_limits):,.0f}")
    
    print(f"\nImprovement:")
    print(f"Per customer: ${optimized_mean - baseline_mean:.2f} ({improvement:+.1f}%)")
    print(f"Total: ${optimized_total - baseline_total:,.2f}")

    #calculate Loss Rate
    total_losses_opt = 0
    total_exposure_opt = 0
    for i in range(len(X_test)):
        if optimized_limits[i] > 0:  
            util = X_test.iloc[i]["RevolvingUtilizationOfUnsecuredLines"]
            if util < 0.05 or util > 1:
                util = 0.3
            exposure = optimized_limits[i] * util
            total_exposure_opt += exposure
            if y_test.iloc[i] == 1:  
                total_losses_opt += exposure * 0.85  

    loss_rate = (total_losses_opt / total_exposure_opt * 100) if total_exposure_opt > 0 else 0
    print(f"\nLoss Rate: {loss_rate:.1f}%")

eval()