import pandas as pd
import joblib
import os
import shap
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# ---------------- LOAD DATA ----------------
df = pd.read_excel("data/E Commerce Dataset.xlsx", sheet_name="E Comm")


# ---------------- DROP ID COLUMNS ----------------
for col in ["CustomerID", "ID", "UserID"]:
    if col in df.columns:
        df.drop(columns=[col], inplace=True)


# ---------------- TARGET ----------------
target = "Churn"
X = df.drop(columns=[target])
y = df[target]

print("Churn rate in dataset:", round(y.mean(), 3))


# ---------------- HANDLE MISSING ----------------
num_cols = X.select_dtypes(include=["int64", "float64"]).columns
cat_cols = X.select_dtypes(include=["object"]).columns

X[num_cols] = X[num_cols].fillna(X[num_cols].median())

for col in cat_cols:
    X[col] = X[col].fillna(X[col].mode()[0])


# ---------------- ENCODING ----------------
label_encoders = {}

for col in cat_cols:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col])
    label_encoders[col] = le


# ---------------- REMOVE LOW VARIANCE FEATURES ----------------
low_var = X.nunique()
drop_cols = low_var[low_var < 2].index.tolist()

if drop_cols:
    print("Dropping low-variance columns:", drop_cols)
    X.drop(columns=drop_cols, inplace=True)


# ---------------- TRAIN TEST SPLIT ----------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# ---------------- STRONGER MODEL ----------------
model = RandomForestClassifier(
    n_estimators=400,
    max_depth=8,
    min_samples_leaf=10,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)


# ---------------- EVALUATION ----------------
y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))


# ---------------- SAVE ----------------
os.makedirs("model", exist_ok=True)

joblib.dump(model, "model/churn_model.pkl")
joblib.dump(label_encoders, "model/label_encoders.pkl")
joblib.dump(list(X.columns), "model/feature_names.pkl")


# ---------------- SHAP ----------------
background = X_train.sample(min(200, len(X_train)), random_state=42)

explainer = shap.TreeExplainer(model, background)

joblib.dump(background, "model/shap_background.pkl")
joblib.dump(explainer, "model/shap_explainer.pkl")


print("\nModel + SHAP explainer saved!")
