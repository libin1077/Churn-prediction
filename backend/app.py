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
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    client.server_info()  # Test connection
    db = client["churndb"]
    users_collection = db["users"]
    reports_collection = db["reports"]
    print("✅ MongoDB connected")
except Exception as e:
    print(f"⚠️ MongoDB not available: {e}")
    users_collection = None
    reports_collection = None

# =====================================================
# LOAD MODEL & ARTIFACTS
# =====================================================
try:
    model = joblib.load("model/churn_model.pkl")
    label_encoders = joblib.load("model/label_encoders.pkl")
    feature_names = joblib.load("model/feature_names.pkl")
    explainer = shap.TreeExplainer(model)
    print("✅ Model loaded successfully")
except Exception as e:
    print(f"⚠️ Model files not found: {e}")
    model = None
    label_encoders = {}
    feature_names = []
    explainer = None

# =====================================================
# LOAD LLM (Phi-3.5-mini GGUF for AI explanation)
# =====================================================
from llama_cpp import Llama
from huggingface_hub import hf_hub_download

model_repo = "bartowski/Phi-3.5-mini-instruct-GGUF"
model_file = "Phi-3.5-mini-instruct-Q4_K_M.gguf"
llm_model = None

try:
    print("📥 Downloading GGUF model... (one-time, may take 2-5 minutes)")
    gguf_model_path = hf_hub_download(repo_id=model_repo, filename=model_file)
    llm_model = Llama(model_path=gguf_model_path, n_gpu_layers=0, verbose=False)
    print("✅ GGUF model loaded successfully")
except Exception as e:
    print(f"⚠️ GGUF model loading failed: {e}")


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
# GENERATE THESIS FROM XAI
# =====================================================
def generate_thesis_from_xai(top_features, overall_churn):
    """
    Generate detailed thesis analysis from SHAP feature importances
    """
    if not top_features:
        return {
            "thesis_analysis": "Insufficient data for analysis.",
            "common_reason": "Unknown factors",
            "avoid_churn_points": ["Collect more customer data", "Monitor customer satisfaction metrics", "Implement retention programs"]
        }
    
    # Feature explanations mapping
    feature_explanations = {
        "total_charges": "High service costs are driving customers away",
        "monthly_charges": "Excessive monthly fees increase churn risk",
        "tenure": "New customers are more likely to churn",
        "contract_length": "Short-term contracts increase churn probability",
        "internet_speed": "Low internet speeds lead to customer dissatisfaction",
        "device_protection": "Lack of protection plans affects retention",
        "online_security": "Security concerns influence customer loyalty",
        "customer_service_calls": "High support calls indicate unresolved issues",
        "technical_issues": "Recurring technical problems drive churn",
        "payment_method": "Payment friction affects customer retention",
    }
    
    top_feature = top_features[0]["feature"].lower() if top_features else "Unknown"
    
    # If LLM is available, use it for detailed explanation
    if llm_model is not None:
        try:
            feature_text = ", ".join([f['feature'] for f in top_features[:5]])
            
            prompt = f"""Analyze customer churn based on these factors:
- Overall churn probability: {overall_churn}%
- Top factors: {feature_text}

Provide:
1. A brief thesis on why churn occurs (2-3 sentences)
2. The most common reason for churn (1 sentence)
3. Three actionable points to reduce churn (bullet points)

Format as JSON with keys: thesis_analysis, common_reason, avoid_churn_points (array of strings)."""
            
            response = llm_model.create_chat_completion(
                messages=[
                    {"role": "system", "content": "You are a business analyst. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.7
            )
            
            import json
            response_text = response["choices"][0]["message"]["content"]
            
            # Try to extract JSON from response
            try:
                result = json.loads(response_text)
                return result
            except:
                pass
        except Exception as e:
            print(f"⚠️ LLM Error: {e}")
    
    # Fallback: Generate detailed explanation without LLM
    top_feature_name = top_features[0]["feature"]
    
    # Create detailed common reason
    common_reason = feature_explanations.get(top_feature.lower(), f"{top_feature_name} is the primary factor")
    
    if overall_churn > 70:
        common_reason += " (CRITICAL - Very high churn risk detected)"
    elif overall_churn > 50:
        common_reason += " (HIGH - Significant retention issues)"
    elif overall_churn > 30:
        common_reason += " (MODERATE - Close monitoring needed)"
    else:
        common_reason += " (LOW - Manageable churn rate)"
    
    # Generate action points based on top features
    avoid_points = []
    
    # Multi-feature strategy
    if len(top_features) >= 3:
        avoid_points.append(f"Address {top_features[0]['feature']} immediately (highest impact factor)")
        avoid_points.append(f"Simultaneously improve {top_features[1]['feature']} and {top_features[2]['feature']}")
        avoid_points.append("Implement comprehensive retention strategy targeting all three factors")
    elif len(top_features) >= 2:
        avoid_points.append(f"Prioritize improving {top_features[0]['feature']} (highest impact)")
        avoid_points.append(f"Work on {top_features[1]['feature']} as secondary focus")
        avoid_points.append("Monitor progress with customer satisfaction surveys")
    else:
        avoid_points.append(f"Focus on improving {top_features[0]['feature']}")
        avoid_points.append("Conduct customer interviews to understand pain points")
        avoid_points.append("Implement targeted solutions based on feedback")
    
    thesis = f"Our analysis shows that {common_reason.capitalize()}. The primary drivers of customer churn are identified through machine learning analysis of historical patterns. Immediate action is required to address these factors and improve customer retention rates."
    
    return {
        "thesis_analysis": thesis,
        "common_reason": common_reason,
        "avoid_churn_points": avoid_points
    }

# =====================================================
# UPDATED XAI GENERATOR (compatibility function)
# =====================================================
def generate_llm_explanation(top_features, overall_churn):
    """
    Generate text explanation using GGUF model
    """
    if not top_features:
        return "Insufficient information to generate AI explanation."

    feature_text = ", ".join(
        [f"{f['feature']} (impact {round(f['impact'],4)})" for f in top_features]
    )

    if llm_model is None:
        return f"Churn Probability: {overall_churn}%. Key factors: {feature_text}. Recommend improving customer engagement and monitoring these metrics closely."

    prompt = f"""A machine learning model predicted customer churn.

Overall churn probability: {overall_churn}%

Top contributing factors: {feature_text}

Provide a brief 3-4 sentence analysis of why customers churn and one suggestion to reduce it."""

    try:
        response = llm_model.create_chat_completion(
            messages=[
                {"role": "system", "content": "You are an expert business analyst specializing in customer churn. Be concise."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        return response["choices"][0]["message"]["content"]
    
    except Exception as e:
        print(f"⚠️ LLM Generation Error: {e}")
        return f"Churn risk: {overall_churn}% - Top factors: {feature_text}"

    
# =====================================================
# HEALTH CHECK
# =====================================================
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "model_loaded": model is not None,
        "llm_loaded": llm_model is not None,
        "mongodb_available": users_collection is not None
    })

# =====================================================
# REGISTER
# =====================================================
@app.route("/register", methods=["POST"])
def register():
    try:
        if users_collection is None:
            return jsonify({"error": "Database not available"}), 500
            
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
        if users_collection is None:
            return jsonify({"error": "Database not available"}), 500
            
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
        if model is None:
            return jsonify({"error": "Model not loaded. Check server health."}), 500
            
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
        ai_analysis = generate_llm_explanation(top_features, overall_churn)
        thesis_output = generate_thesis_from_xai(top_features, overall_churn)

        if reports_collection is not None:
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
        if model is None:
            return jsonify({"error": "Model not loaded. Check server health."}), 500
            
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

        if reports_collection is not None:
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
    if reports_collection is None:
        return jsonify({"error": "Database not available"}), 500
    data = list(reports_collection.find(
        {"username": username},
        {"_id": 0}
    ))
    return jsonify(data)

# =====================================================
# RUN SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)