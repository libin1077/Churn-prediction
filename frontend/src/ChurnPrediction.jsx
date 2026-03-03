import React, { useState, useEffect } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

const COLORS = ["#ff4d4f", "#22c55e"];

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
          <div style={{ width: "100%", height: 350, marginTop: 45 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie data={chartData} dataKey="value" outerRadius={120} label>
                  {chartData.map((entry, index) => (
                    <Cell key={index} fill={COLORS[index]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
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

        {/* XAI DISPLAY */}
        {xai.length > 0 && (
          <div style={{ marginTop: 30, textAlign: "center" }}>
            <h3 style={{ marginBottom: 15 }}>
              Top Factors Influencing Churn
            </h3>
            {xai.map((item, index) => (
              <div key={index} style={{ marginBottom: 6 }}>
                {index + 1}. {item.feature} — {item.impact.toFixed(4)}
              </div>
            ))}
          </div>
        )}

        {commonReason && (
          <div style={{ marginTop: 30, textAlign: "center" }}>
            <h3>Common Reason for Churn</h3>
            <p style={{ maxWidth: "900px", margin: "0 auto" }}>
              {commonReason}
            </p>
          </div>
        )}

        {avoidPoints.length > 0 && (
          <div style={{ marginTop: 25 }}>
            <h3 style={{ textAlign: "center" }}>
              Action Plan to Reduce Churn
            </h3>
            <ul style={{ maxWidth: "700px", margin: "0 auto" }}>
              {avoidPoints.map((point, index) => (
                <li key={index}>{point}</li>
              ))}
            </ul>
          </div>
        )}

      </div>
    </div>
  );
}

export default ChurnPrediction;