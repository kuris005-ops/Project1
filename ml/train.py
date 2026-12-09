import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np
import pickle
import os

def clean_outliers(df):
    df_clean = df.copy()

    # Capping extreme outliers to 200% of credit limit used
    df_clean.loc[df_clean["RevolvingUtilizationOfUnsecuredLines"] > 2, "RevolvingUtilizationOfUnsecuredLines"] = 2

    # Capping extreme outliers to double the 99th percentile of DebtRatio
    debt_limit = df_clean["DebtRatio"].quantile(0.99) * 2
    df_clean.loc[df_clean["DebtRatio"] > debt_limit, "DebtRatio"] = debt_limit

    # Capping extreme income outliers to 99th percentile of MonthlyIncome
    income_limit = df_clean["MonthlyIncome"].quantile(0.99)
    df_clean.loc[df_clean["MonthlyIncome"]>income_limit,"MonthlyIncome"] = income_limit

    # age=0 ???
    df_clean.loc[df_clean["age"] == 0, "age"] = np.nan

    # Cap missed payments at 20 anymore than that is equally bad
    for col in ["NumberOfTime30-59DaysPastDueNotWorse","NumberOfTimes90DaysLate", "NumberOfTime60-89DaysPastDueNotWorse"]:
        df_clean.loc[df_clean[col]>20,col] = 20
    
    return df_clean


def new_features(df):
    df_cpy = df.copy()

    # group late payments
    df_cpy["TotalTimesPastDue"] = (df_cpy["NumberOfTime30-59DaysPastDueNotWorse"]+
        df_cpy["NumberOfTimes90DaysLate"]+df_cpy["NumberOfTime60-89DaysPastDueNotWorse"]
    )
    
    # isolate extreme late payments
    df_cpy["HasSeriousPastDue"] = (df_cpy["NumberOfTimes90DaysLate"] > 0).astype(int)
    
    # isolate high users as they are higher risk of crossing limit
    df_cpy["HighUtilization"] = (df_cpy["RevolvingUtilizationOfUnsecuredLines"] > 0.8).astype(int)
    return df_cpy
    


def train():
    df = pd.read_csv("data/GiveMeSomeCredit-training.csv")
    df = clean_outliers(df)
    df = new_features(df)
    features = df[["RevolvingUtilizationOfUnsecuredLines","age","NumberOfTime30-59DaysPastDueNotWorse","DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate","NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents", "TotalTimesPastDue", "HasSeriousPastDue", "HighUtilization"]]
    label = df["SeriousDlqin2yrs"]
    features = features.to_numpy()
    label = label.to_numpy()

    # 80/20 train/test split
    X_train, X_test, y_train, y_test = train_test_split(features,label,test_size=0.2,stratify=label, random_state = 67)

    # fill NA vals with col median
    imputer = SimpleImputer(strategy="median")
    imputer.fit(X_train)
    X_train = imputer.transform(X_train)
    X_test  = imputer.transform(X_test)

    # normalize data
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = LogisticRegression(max_iter=2000)
    model.fit(X_train, y_train)

    probs = model.predict_proba(X_test)

    probs_class1 = probs[:, 1]
    auc = roc_auc_score(y_test, probs_class1)
    print("AUC: ", auc)
    default_rate = y_test.mean()
    print("Default Rate in Test Set:", default_rate)

    probs = model.predict_proba(X_test)[:, 1]
    preds = (probs >= 0.5).astype(int)

    precision = precision_score(y_test, preds)
    recall = recall_score(y_test, preds)

    print("Precision (0.5 threshold):", precision)
    print("Recall (0.5 threshold):", recall)

    return model, scaler, imputer

# store ml artifacts to avoid retraining and loading data
def save_artifacts(model, scaler, imputer):
    with open("models/model.pkl", 'wb') as f:
        pickle.dump(model,f)

    with open("models/scaler.pkl", 'wb') as f:
        pickle.dump(scaler, f)
    
    with open("models/imputer.pkl", 'wb') as f:
        pickle.dump(imputer, f)
    
    print("Saved to models folder")

if __name__ == "__main__":
    model, scaler, imputer = train()
    save_artifacts(model,scaler,imputer)

