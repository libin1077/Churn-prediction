from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from pymongo import MongoClient
import pandas as pd
import joblib
import io
import numpy as np

app = Flask(__name__)
CORS(app)
bcrypt = Bcrypt(app)

# ---------- MONGODB CONNECTION ----------
client = MongoClient("mongodb://localhost:27017/")
db = client["churndb"]
users_collection = db["users"]

# ---------- LOAD MODEL & ARTIFACTS ----------
model = joblib.load("model/churn_model.pkl")
label_encoders = joblib.load("model/label_encoders.pkl")
feature_names = joblib.load("model/feature_names.pkl")
explainer = joblib.load("model/shap_explainer.pkl")


# =====================================================
# 🔐 REGISTER USER
# =====================================================
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    if users_collection.find_one({"username": username}):
        return jsonify({"error": "User already exists"}), 400

    hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

    users_collection.insert_one({
        "username": username,
        "password": hashed_pw
    })

    return jsonify({"success": True, "message": "User registered successfully"})


# =====================================================
# 🔐 LOGIN USER
# =====================================================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    user = users_collection.find_one({"username": username})

    if not user:
        return jsonify({"success": False, "error": "User not found"}), 401

    if not bcrypt.check_password_hash(user["password"], password):
        return jsonify({"success": False, "error": "Invalid password"}), 401

    return jsonify({
        "success": True,
        "username": username
    })


# =====================================================
# 📊 CHURN PREDICTION
# =====================================================
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    filename = file.filename.lower()

    # ---------------- READ FILE ----------------
    if filename.endswith(".csv"):
        df = pd.read_csv(file, encoding="latin1")
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(file)
    else:
        return jsonify({"error": "Unsupported file type"}), 400

    # ---------------- DROP ID ----------------
    for col in ["CustomerID", "Customer ID", "ID", "UserID"]:
        if col in df.columns:
            df.drop(col, axis=1, inplace=True)

    # ---------------- HANDLE MISSING ----------------
    num_cols = df.select_dtypes(include=["int64", "float64"]).columns
    cat_cols = df.select_dtypes(include=["object"]).columns

    df[num_cols] = df[num_cols].fillna(df[num_cols].median())
    for col in cat_cols:
        df[col] = df[col].fillna(df[col].mode()[0])

    # ---------------- ENCODE ----------------
    for col, le in label_encoders.items():
        if col in df.columns:
            df[col] = df[col].map(
                lambda x: le.transform([x])[0] if x in le.classes_ else -1
            )

    # ---------------- REMOVE TARGET ----------------
    if "Churn" in df.columns:
        df.drop("Churn", axis=1, inplace=True)

    # ---------------- ENSURE FEATURE ORDER ----------------
    X = df[feature_names]

    # ---------------- PREDICT ----------------
    preds = model.predict(X)
    probs = model.predict_proba(X)[:, 1]

    df["churn_prediction"] = preds
    df["churn_probability"] = probs

    overall_churn = round(float(probs.mean()) * 100, 2)

    # ---------------- XAI ----------------
    sample = X.iloc[:min(100, len(X))]
    shap_values = explainer.shap_values(sample)

    if isinstance(shap_values, list):
        shap_values = shap_values[1]

    mean_impact = np.abs(shap_values).mean(axis=0)

    top_features = sorted(
        [
            {"feature": feature_names[i], "impact": float(mean_impact[i])}
            for i in range(len(feature_names))
        ],
        key=lambda x: x["impact"],
        reverse=True
    )[:5]

    return jsonify({
        "overall_churn_probability": overall_churn,
        "top_features": top_features,
        "records": df.head(100).to_dict(orient="records")
    })


# =====================================================
# ⬇️ DOWNLOAD CSV
# =====================================================
@app.route("/download", methods=["POST"])
def download():
    data = request.json
    df = pd.DataFrame(data)

    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)

    return send_file(
        io.BytesIO(buffer.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="churn_predictions.csv"
    )


# =====================================================
# ▶️ RUN SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=True)
