from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from pymongo import MongoClient
import pandas as pd
import joblib
import io
import numpy as np
from datetime import datetime

app = Flask(__name__)
CORS(app)
bcrypt = Bcrypt(app)

# ---------- MONGODB CONNECTION ----------
client = MongoClient("mongodb://localhost:27017/")
db = client["churndb"]
users_collection = db["users"]
reports_collection = db["reports"]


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
    try:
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

    except Exception as e:
        print("🔥 REGISTER ERROR:", e)
        return jsonify({"error": str(e)}), 500


# =====================================================
# 🔐 LOGIN USER
# =====================================================
@app.route("/login", methods=["POST"])
def login():
    try:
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

    except Exception as e:
        print("🔥 LOGIN ERROR:", e)
        return jsonify({"error": str(e)}), 500


# =====================================================
# 📊 CHURN PREDICTION
# =====================================================
@app.route("/predict", methods=["POST"])
def predict():
    try:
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
        for col in feature_names:
            if col not in df.columns:
                df[col] = 0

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

        shap_values = np.array(shap_values)
        mean_impact = np.mean(np.abs(shap_values), axis=0)

        top_features = sorted(
            [
                {
                    "feature": feature_names[i],
                    "impact": float(np.ravel(mean_impact[i])[0])
                }
                for i in range(len(feature_names))
            ],
            key=lambda x: x["impact"],
            reverse=True
        )[:5]
        
        # ---------------- GRAPH DATA ----------------
        churn_counts = {
            "churn": int((df["churn_prediction"] == 1).sum()),
            "not_churn": int((df["churn_prediction"] == 0).sum())
        }

        churn_df = df[df["churn_prediction"] == 1]

        username = request.form.get("username", "guest")

        # Count churn vs retained
        churn_count = int((df["churn_prediction"] == 1).sum())
        not_churn_count = int((df["churn_prediction"] == 0).sum())

        reports_collection.insert_one({
            "username": username,
            "date": datetime.now(),
            "overall_churn_probability": overall_churn,
            "churn": churn_count,
            "retained": not_churn_count,
            "top_features": top_features
        })


        return jsonify({
            "overall_churn_probability": overall_churn,
            "top_features": top_features,
            "records": churn_df.to_dict(orient="records"),
            "churn_counts": churn_counts
        })


    except Exception as e:
        print("🔥 PREDICTION ERROR:", e)
        return jsonify({"error": str(e)}), 500


# =====================================================
# ⬇️ DOWNLOAD CSV
# =====================================================
@app.route("/download", methods=["POST"])
def download():
    try:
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

    except Exception as e:
        print("🔥 DOWNLOAD ERROR:", e)
        return jsonify({"error": str(e)}), 500


@app.route("/reports/<username>", methods=["GET"])
def get_reports(username):
    data = list(reports_collection.find(
        {"username": username},
        {"_id": 0}
    ))

    return jsonify(data)



# =====================================================
# ▶️ RUN SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=True)
