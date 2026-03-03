from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from pymongo import MongoClient
import pandas as pd
import joblib
import io
import numpy as np
from datetime import datetime
import shap

app = Flask(__name__)
CORS(app)
bcrypt = Bcrypt(app)

# =====================================================
# DATABASE CONNECTION
# =====================================================
client = MongoClient("mongodb://localhost:27017/")
db = client["churndb"]
users_collection = db["users"]
reports_collection = db["reports"]

# =====================================================
# LOAD MODEL & ARTIFACTS
# =====================================================
model = joblib.load("model/churn_model.pkl")
label_encoders = joblib.load("model/label_encoders.pkl")
feature_names = joblib.load("model/feature_names.pkl")

explainer = shap.TreeExplainer(model)

# =====================================================
# COMMON PREPROCESS FUNCTION
# =====================================================
def preprocess_dataframe(df):

    for col in ["CustomerID", "Customer ID", "ID", "UserID"]:
        if col in df.columns:
            df.drop(col, axis=1, inplace=True)

    num_cols = df.select_dtypes(include=["int64", "float64"]).columns
    cat_cols = df.select_dtypes(include=["object"]).columns

    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    for col in cat_cols:
        if not df[col].mode().empty:
            df[col] = df[col].fillna(df[col].mode()[0])
        else:
            df[col] = df[col].fillna("Unknown")

    for col, le in label_encoders.items():
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: le.transform([x])[0] if x in le.classes_ else -1
            )

    if "Churn" in df.columns:
        df.drop("Churn", axis=1, inplace=True)

    for col in feature_names:
        if col not in df.columns:
            df[col] = 0

    X = df[feature_names]
    X = X.astype(float)

    return df, X

# =====================================================
# SAFE SHAP FUNCTION
# =====================================================
def compute_shap_top_features(X):
    try:
        sample = X.iloc[:min(100, len(X))]
        shap_values = explainer(sample)

        if len(shap_values.values.shape) == 3:
            shap_array = shap_values.values[:, :, 1]
        else:
            shap_array = shap_values.values

        mean_impact = np.mean(np.abs(shap_array), axis=0)

        top_features = sorted(
            [
                {
                    "feature": feature_names[i],
                    "impact": float(mean_impact[i])
                }
                for i in range(len(feature_names))
            ],
            key=lambda x: x["impact"],
            reverse=True
        )[:5]

        return top_features

    except Exception as e:
        print("🔥 XAI ERROR:", e)
        return []

# =====================================================
# UPDATED XAI GENERATOR
# =====================================================
def generate_thesis_from_xai(top_features, overall_churn):

    if not top_features:
        return {
            "thesis_analysis": "Insufficient data for detailed churn explanation.",
            "common_reason": "Model could not determine dominant churn drivers.",
            "avoid_churn_points": []
        }

    analysis_lines = []

    analysis_lines.append(
        f"The predictive model estimates an overall churn probability of {overall_churn}%. "
        "Explainable AI using SHAP identifies statistically dominant variables influencing churn."
    )

    impact_levels = []
    feature_names_list = []

    for feature in top_features:
        impact = feature["impact"]
        fname = feature["feature"]
        feature_names_list.append(fname)

        if impact > 0.15:
            level = "Critical"
        elif impact > 0.08:
            level = "High"
        else:
            level = "Moderate"

        impact_levels.append((fname, level))

        analysis_lines.append(
            f"- {fname}: Impact Score {round(impact,4)} ({level} Influence)"
        )

    analysis_lines.append(
        "High-impact variables demonstrate structural dissatisfaction patterns, "
        "behavioral instability, and economic sensitivity among customers."
    )

    analysis_lines.append(
        "The interaction of these features indicates that churn is not random but driven "
        "by measurable behavioral and service-related factors."
    )

    detailed_analysis = " ".join(analysis_lines)

    # Common reason summary
    common_reason = (
        f"Customers are primarily churning due to high influence of {', '.join(feature_names_list[:3])}. "
        "These factors collectively suggest dissatisfaction related to pricing sensitivity, "
        "contract rigidity, service experience, or engagement decline."
    )

    # Objective action plan
    avoid_points = [
        "Segment high-risk customers using SHAP impact scores and prioritize proactive retention.",
        "Design personalized pricing or loyalty incentives for customers influenced by cost-related features.",
        "Improve service responsiveness where service-quality features show high contribution.",
        "Introduce early engagement monitoring for customers showing behavioral decline indicators.",
        "Deploy predictive retention campaigns before churn probability exceeds critical threshold."
    ]

    return {
        "thesis_analysis": detailed_analysis,
        "common_reason": common_reason,
        "avoid_churn_points": avoid_points
    }
# =====================================================
# REGISTER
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

        return jsonify({"success": True})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# LOGIN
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

        return jsonify({"success": True, "username": username})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# MODEL SCHEMA
# =====================================================
@app.route("/model-schema", methods=["GET"])
def model_schema():
    try:
        schema = {}
        for col, le in label_encoders.items():
            schema[col] = list(le.classes_)

        return jsonify({
            "features": feature_names,
            "categories": schema
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# FILE PREDICTION
# =====================================================
@app.route("/predict", methods=["POST"])
def predict_file():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["file"]
        filename = file.filename.lower()

        if filename.endswith(".csv"):
            df = pd.read_csv(file, encoding="latin1")
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file)
        else:
            return jsonify({"error": "Unsupported file type"}), 400

        username = request.form.get("username", "guest")

        df, X = preprocess_dataframe(df)

        preds = model.predict(X)
        probs = model.predict_proba(X)[:, 1]

        df["churn_prediction"] = preds
        df["churn_probability"] = probs

        overall_churn = round(float(probs.mean()) * 100, 2)
        churn_count = int((preds == 1).sum())
        not_churn_count = int((preds == 0).sum())

        top_features = compute_shap_top_features(X)
        thesis_output = generate_thesis_from_xai(top_features, overall_churn)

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
            "churn_counts": {
                "churn": churn_count,
                "not_churn": not_churn_count
            },
            "top_features": top_features,
            "thesis_analysis": thesis_output["thesis_analysis"],
            "common_reason": thesis_output["common_reason"],
            "avoid_churn_points": thesis_output["avoid_churn_points"],
            "records": df.to_dict(orient="records")
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# MANUAL PREDICTION
# =====================================================
@app.route("/predict-manual", methods=["POST"])
def predict_manual():
    try:
        payload = request.json
        username = payload.get("username", "guest")
        data = payload.get("data", [])

        if not data:
            return jsonify({"error": "No data provided"}), 400

        df = pd.DataFrame(data)
        df, X = preprocess_dataframe(df)

        probs_all = model.predict_proba(X)

        # Find index of churn class safely
        churn_index = list(model.classes_).index(1)

        probs = probs_all[:, churn_index]

        threshold = 0.5  # or 0.65 if you prefer
        preds = (probs > threshold).astype(int)

        df["churn_prediction"] = preds
        df["churn_probability"] = probs

        overall_churn = round(float(probs.mean()) * 100, 2)
        churn_count = int((preds == 1).sum())
        not_churn_count = int((preds == 0).sum())

        top_features = compute_shap_top_features(X)
        thesis_output = generate_thesis_from_xai(top_features, overall_churn)

        reports_collection.insert_one({
            "username": username,
            "date": datetime.now(),
            "overall_churn_probability": overall_churn,
            "churn": churn_count,
            "retained": not_churn_count,
            "top_features": top_features
        })
        print("Classes:", model.classes_)

        return jsonify({
            "overall_churn_probability": overall_churn,
            "churn_counts": {
                "churn": churn_count,
                "not_churn": not_churn_count
            },
            "top_features": top_features,
            "thesis_analysis": thesis_output["thesis_analysis"],
            "common_reason": thesis_output["common_reason"],
            "avoid_churn_points": thesis_output["avoid_churn_points"],
            "records": df.to_dict(orient="records")
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =====================================================
# DOWNLOAD CSV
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
        return jsonify({"error": str(e)}), 500

# =====================================================
# GET REPORTS
# =====================================================
@app.route("/reports/<username>", methods=["GET"])
def get_reports(username):
    data = list(reports_collection.find(
        {"username": username},
        {"_id": 0}
    ))
    return jsonify(data)

# =====================================================
# RUN SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=True)