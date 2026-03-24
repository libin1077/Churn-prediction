import React, { useState, useEffect } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as BarTooltip,
} from "recharts";

const COLORS = ["#ff4d4f", "#22c55e"];

// Feature explanations for XAI
const featureExplanations = {
  "tenure": "Customers with shorter tenure are at higher risk. New customers in their first 6 months require stronger onboarding, engagement programs, and support to build loyalty.",
  "complain": "High complaint volume indicates service issues. Customers who complain frequently may churn if issues aren't resolved quickly. Improve complaint resolution processes and follow-up care.",
  "cashbackamount": "Low cashback rewards reduce incentive to stay. Consider increasing rewards for loyal customers or offering personalized incentive programs.",
  "dayssincelastorder": "Customers with longer gaps since last purchase are disengaging. Re-engagement campaigns, exclusive offers, or personalized recommendations can revive dormant customers.",
  "maritalstatus": "Relationship status correlates with purchasing behavior and commitment. Single customers may have different needs. Tailor offerings based on life stage.",
  "monthlycharges": "High monthly fees increase churn risk. Review pricing strategy, offer tiered plans, or bundle services to provide better value perception.",
  "totalcharges": "Customers with low total spend may view you as non-essential. Build stronger relationships and increase engagement with lower-value customers.",
  "contractlength": "Month-to-month contracts increase churn. Incentivize longer commitments with discounts or exclusive benefits.",
  "internetspeed": "Poor service quality drives dissatisfaction. Upgrade infrastructure, improve service consistency, and communicate improvements to customers.",
  "customservicecalls": "Frequent support calls indicate unresolved issues. Improve first-contact resolution, create better self-service options, and proactively reach out.",
  "accountage": "Account age affects loyalty. New accounts need nurturing; older accounts may feel taken for granted. Implement retention programs for long-standing customers.",
  "daysincelastvisit": "Long gaps in engagement indicate declining interest. Use targeted campaigns, special offers, or personalized content to re-engage dormant users.",
  "clickedads": "Low ad engagement suggests poor targeting or interest mismatch. Refine marketing strategy and messaging to better align with customer interests.",
  "paymentmethod": "Payment friction affects retention. Simplify checkout, offer multiple payment options, and provide secure, easy payment methods.",
  "productpurchased": "Product mix affects loyalty. Analyze which products have higher churn and optimize inventory or marketing around stickier products.",
  "returnfrequency": "High return rates indicate product dissatisfaction. Focus on product quality, better descriptions, and customer expectations management.",
};

// Function to get explanation for a feature
const getFeatureExplanation = (featureName) => {
  const lowerFeature = featureName.toLowerCase();
  for (const [key, explanation] of Object.entries(featureExplanations)) {
    if (lowerFeature.includes(key) || key.includes(lowerFeature)) {
      return explanation;
    }
  }
  return "This factor significantly influences customer churn behavior. Analyze this metric closely and develop targeted strategies to improve customer retention.";
};

function ChurnPrediction() {

  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [resultData, setResultData] = useState([]);
  const [xai, setXai] = useState([]);
  const [chartData, setChartData] = useState([]);
  const [showDownload, setShowDownload] = useState(false);

  const [mode, setMode] = useState("file");
  const [schema, setSchema] = useState(null);
  const [manualData, setManualData] = useState([]);

  const [commonReason, setCommonReason] = useState("");
  const [avoidPoints, setAvoidPoints] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:5000/model-schema")
      .then((res) => res.json())
      .then((data) => {
        setSchema(data);
        if (data.features) {
          const emptyRow = {};
          data.features.forEach((f) => (emptyRow[f] = ""));
          setManualData([emptyRow]);
        }
      })
      .catch(() => console.log("Schema load failed"));
  }, []);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const upload = () => {
    if (!file) {
      alert("Please select a file first!");
      return;
    }

    const form = new FormData();
    form.append("file", file);
    form.append("username", localStorage.getItem("username"));

    setStatus("Processing...");
    setXai([]);
    setShowDownload(false);
    setChartData([]);
    setCommonReason("");
    setAvoidPoints([]);

    fetch("http://127.0.0.1:5000/predict", {
      method: "POST",
      body: form,
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.error) {
          setStatus(data.error);
          return;
        }

        setResultData(data.records);
        setStatus(
          `Prediction done!\nOverall Churn Probability: ${data.overall_churn_probability}%`
        );

        setXai(data.top_features || []);
        setCommonReason(data.common_reason || "");
        setAvoidPoints(data.avoid_churn_points || []);

        if (data.churn_counts) {
          setChartData([
            { name: "Churn", value: data.churn_counts.churn },
            { name: "Retained", value: data.churn_counts.not_churn },
          ]);
        }

        setShowDownload(true);
      })
      .catch(() => setStatus("Server error. Please try again."));
  };

const handleManualChange = (rowIndex, column, value) => {
  const updated = [...manualData];
  updated[rowIndex][column] = value;
  setManualData(updated);
};

const addRow = () => {
  if (!schema) return;
  const newRow = {};
  schema.features.forEach((f) => (newRow[f] = ""));
  setManualData([...manualData, newRow]);
};

const predictManual = () => {
  fetch("http://127.0.0.1:5000/predict-manual", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: localStorage.getItem("username"),
      data: manualData,
    }),
  })
    .then((res) => res.json())
    .then((data) => {
      if (data.error) {
        setStatus(data.error);
        return;
      }

      setResultData(data.records);
      setStatus(
        `Manual Prediction done!\nOverall Churn Probability: ${data.overall_churn_probability}%`
      );

      setXai(data.top_features || []);
      setCommonReason(data.common_reason || "");
      setAvoidPoints(data.avoid_churn_points || []);

      if (data.churn_counts) {
        setChartData([
          { name: "Churn", value: data.churn_counts.churn },
          { name: "Retained", value: data.churn_counts.not_churn },
        ]);
      }

      setShowDownload(false);
    })
    .catch(() => setStatus("Server error."));
};


  const download = () => {
    fetch("http://127.0.0.1:5000/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(resultData),
    })
      .then((res) => res.blob())
      .then((blob) => {
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "churn_predictions.csv";
        a.click();
      });
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        width: "100vw",
        background: "#0b1220",
        display: "flex",
        justifyContent: "center",
        color: "#e2e8f0",
        fontFamily: "sans-serif",
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: "1100px",
          background: "#0b1220",
          padding: "30px",
          borderRadius: "16px",
          boxShadow: "0 10px 30px rgba(0,0,0,0.4)",
        }}
      >
        <h2 style={{ textAlign: "center", marginBottom: 25 }}>
          Customer Churn Prediction
        </h2>

        {/* MODE SWITCH */}
        <div style={{ textAlign: "center", marginBottom: 20 }}>
          <button
            onClick={() => setMode("file")}
            style={{
              marginRight: 10,
              padding: "8px 18px",
              background: mode === "file" ? "#2563eb" : "#374151",
              border: "none",
              borderRadius: "8px",
              color: "#fff",
              cursor: "pointer",
            }}
          >
            Upload File
          </button>

          <button
            onClick={() => setMode("manual")}
            style={{
              padding: "8px 18px",
              background: mode === "manual" ? "#2563eb" : "#374151",
              border: "none",
              borderRadius: "8px",
              color: "#fff",
              cursor: "pointer",
            }}
          >
            Manual Entry
          </button>
        </div>

        {/* FILE MODE */}
        {mode === "file" && (
          <>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={handleFileChange}
              id="fileUpload"
              style={{ display: "none" }}
            />

            <label
              htmlFor="fileUpload"
              style={{
                display: "block",
                margin: "0 auto",
                marginBottom: "20px",
                padding: "18px",
                width: "320px",
                border: "2px dashed #334155",
                borderRadius: "10px",
                cursor: "pointer",
                textAlign: "center",
                background: "#111827",
              }}
            >
              📂 {file ? file.name : "Choose File"}
            </label>

            <div style={{ display: "flex", justifyContent: "center", gap: "12px" }}>
              <button
                onClick={upload}
                style={{
                  padding: "10px 22px",
                  background: "#2563eb",
                  border: "none",
                  borderRadius: "8px",
                  color: "#fff",
                  fontWeight: "bold",
                  cursor: "pointer",
                }}
              >
                Predict
              </button>

              {showDownload && (
                <button
                  onClick={download}
                  style={{
                    padding: "10px 22px",
                    background: "#374151",
                    border: "none",
                    borderRadius: "8px",
                    color: "#fff",
                  }}
                >
                  Download
                </button>
              )}
            </div>
          </>
        )}
        {/* MANUAL MODE */}
        {mode === "manual" && schema && (
          <div style={{ marginTop: 20 }}>
            <div
              style={{
                maxHeight: "300px",
                overflow: "auto",
                border: "1px solid #334155",
                borderRadius: "8px",
              }}
            >
              <table
                style={{
                  width: "100%",
                  borderCollapse: "collapse",
          
                  background: "#111827",
                  color: "#e2e8f0",
                }}
              >
                <thead>
                  <tr>
                    {schema.features.map((feature, index) => (
                      <th
                        key={index}
                        style={{
                          border: "1px solid #334155",
                          padding: "6px",
                          fontSize: "12px",
                        }}
                      >
                        {feature}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {manualData.map((row, rowIndex) => (
                    <tr key={rowIndex}>
                      {schema.features.map((feature, colIndex) => (
                        <td
                          key={colIndex}
                          style={{
                            border: "1px solid #334155",
                            padding: "4px",
                          }}
                        >
                          <input
                            type="text"
                            value={row[feature]}
                            onChange={(e) =>
                              handleManualChange(rowIndex, feature, e.target.value)
                            }
                            style={{
                              width: "100%",
                              background: "#0b1220",
                              color: "#fff",
                              border: "none",
                              outline: "none",
                              fontSize: "12px",
                            }}
                          />
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div style={{ marginTop: 15, textAlign: "center" }}>
              <button
                onClick={addRow}
                style={{
                  padding: "8px 16px",
                  marginRight: "10px",
                  background: "#374151",
                  border: "none",
                  borderRadius: "8px",
                  color: "#fff",
                  cursor: "pointer",
                }}
              >
                Add Row
              </button>

              <button
                onClick={predictManual}
                style={{
                  padding: "8px 18px",
                  background: "#2563eb",
                  border: "none",
                  borderRadius: "8px",
                  color: "#fff",
                  fontWeight: "bold",
                  cursor: "pointer",
                }}
              >
                Predict
              </button>
            </div>
          </div>
        )}

        {status && (
          <div style={{ marginTop: 18, textAlign: "center", color: "#93c5fd" }}>
            {status}
          </div>
        )}

        {chartData.length > 0 && (
          <div style={{ width: "100%", marginTop: 45 }}>
            <h3 style={{ textAlign: "center", marginBottom: 20, color: "#60a5fa" }}>
              📊 Churn vs Retention Overview
            </h3>
            <div style={{ width: "100%", height: 350 }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie 
                    data={chartData} 
                    dataKey="value" 
                    outerRadius={120} 
                    label={({ name, value, percent }) => `${name}: ${value} (${(percent * 100).toFixed(1)}%)`}
                    labelLine={true}
                  >
                    {chartData.map((entry, index) => (
                      <Cell key={index} fill={COLORS[index]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `${value} customers`} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* 🔴 CHURN TABLE ADDED ONLY */}
        {resultData.filter(r => r.churn_prediction === 1).length > 0 && (
          <div style={{ marginTop: 40 }}>
            <h3 style={{ textAlign: "center", marginBottom: 15 }}>
              High Risk Churn Customers
            </h3>

            <div style={{ maxHeight: "300px", overflow: "auto", border: "1px solid #334155", borderRadius: "8px" }}>
              <table style={{ width: "100%", borderCollapse: "collapse", background: "#111827", color: "#e2e8f0" }}>
                <thead>
                  <tr>
                    {Object.keys(resultData[0]).map((key, index) => (
                      <th key={index} style={{ border: "1px solid #334155", padding: "6px", fontSize: "12px" }}>
                        {key}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {resultData
                    .filter(row => row.churn_prediction === 1)
                    .map((row, rowIndex) => (
                      <tr key={rowIndex} style={{ backgroundColor: "rgba(255,0,0,0.08)" }}>
                        {Object.entries(row).map(([key, value], colIndex) => (
                          <td
                            key={colIndex}
                            style={{
                              border: "1px solid #334155",
                              padding: "6px",
                              fontSize: "12px",
                              textAlign: "center",
                              color: key === "churn_probability" ? "#ff4d4f" : "#e2e8f0",
                              fontWeight: key === "churn_probability" ? "bold" : "normal",
                            }}
                          >
                            {typeof value === "number" ? value.toFixed(3) : value?.toString()}
                          </td>
                        ))}
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* XAI DISPLAY - DETAILED */}
        {xai.length > 0 && (
          <div style={{ marginTop: 40, padding: "20px", background: "#1e293b", borderRadius: "10px", border: "1px solid #334155" }}>
            <h3 style={{ marginBottom: 20, textAlign: "center", color: "#60a5fa" }}>
              🎯 Top Factors Influencing Churn
            </h3>
            <div style={{ maxWidth: "900px", margin: "0 auto" }}>
              {xai.map((item, index) => (
                <div key={index} style={{ 
                  marginBottom: 15, 
                  padding: "15px", 
                  background: "#0f172a", 
                  borderRadius: "8px",
                  borderLeft: "4px solid #ff4d4f"
                }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start" }}>
                    <div style={{ flex: 1 }}>
                      <span style={{ fontWeight: "bold", color: "#fbbf24", fontSize: "16px" }}>
                        #{index + 1}: {item.feature}
                      </span>
                      <span style={{ color: "#ff4d4f", fontWeight: "bold", marginLeft: "12px", fontSize: "14px" }}>
                        Impact: {(item.impact * 100).toFixed(2)}%
                      </span>
                    </div>
                  </div>
                  <div style={{ marginTop: "10px", fontSize: "13px", color: "#cbd5e1", lineHeight: "1.5" }}>
                    {getFeatureExplanation(item.feature)}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {commonReason && (
          <div style={{ marginTop: 30, padding: "20px", background: "#1e293b", borderRadius: "10px", border: "1px solid #334155" }}>
            <h3 style={{ marginBottom: 15, color: "#60a5fa" }}> Common Reason for Churn</h3>
            <div style={{ 
              background: "#0f172a", 
              padding: "16px", 
              borderRadius: "8px", 
              borderLeft: "4px solid #fbbf24",
              maxWidth: "900px", 
              margin: "0 auto",
              lineHeight: "1.6",
              color: "#e2e8f0"
            }}>
              {commonReason}
            </div>
          </div>
        )}

        {avoidPoints.length > 0 && (
          <div style={{ marginTop: 30, padding: "20px", background: "#1e293b", borderRadius: "10px", border: "1px solid #334155" }}>
            <h3 style={{ marginBottom: 15, color: "#60a5fa" }}>
                Action Plan to Reduce Churn
            </h3>
            <div style={{ maxWidth: "900px", margin: "0 auto" }}>
              {avoidPoints.map((point, index) => (
                <div key={index} style={{
                  marginBottom: 12,
                  padding: "12px",
                  background: "#0f172a",
                  borderRadius: "8px",
                  borderLeft: "4px solid #22c55e",
                  display: "flex",
                  gap: "12px"
                }}>
                  <span style={{ color: "#22c55e", fontWeight: "bold", minWidth: "24px" }}>
                    {index + 1}.
                  </span>
                  <span style={{ color: "#e2e8f0" }}>{point}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* FEATURE IMPORTANCE BAR CHART */}
        {xai.length > 0 && (
          <div style={{ marginTop: 40, padding: "20px", background: "#1e293b", borderRadius: "10px", border: "1px solid #334155" }}>
            <h3 style={{ marginBottom: 20, textAlign: "center", color: "#60a5fa" }}>
                Feature Impact Analysis (Bar Chart)
            </h3>
            <div style={{ width: "100%", height: 400 }}>
              <ResponsiveContainer>
                <BarChart
                  data={xai.map((item) => ({
                    feature: item.feature.length > 15 ? item.feature.substring(0, 12) + "..." : item.feature,
                    fullFeature: item.feature,
                    impact: parseFloat((item.impact * 100).toFixed(2)),
                  }))}
                  margin={{ top: 20, right: 30, left: 20, bottom: 80 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis 
                    dataKey="feature" 
                    angle={0} 
                    textAnchor="middle" 
                    height={60}
                    tick={{ fill: "#cbd5e1", fontSize: 11 }}
                  />
                  <YAxis 
                    label={{ value: "Impact (%)", angle: -90, position: "insideLeft" }}
                    tick={{ fill: "#cbd5e1" }}
                  />
                  <BarTooltip 
                    contentStyle={{ background: "#0f172a", border: "1px solid #334155", color: "#e2e8f0" }}
                    formatter={(value) => `${value.toFixed(2)}%`}
                    labelFormatter={(label) => `Feature: ${label}`}
                  />
                  <Bar dataKey="impact" fill="#2563eb" name="Impact Score" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div style={{ marginTop: 15, textAlign: "center", color: "#cbd5e1", fontSize: "13px" }}>
              Higher values indicate stronger influence on churn prediction
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

export default ChurnPrediction;