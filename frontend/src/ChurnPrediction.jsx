import React, { useState } from "react";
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
        // padding: "40px",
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
          🚀 Customer Churn Prediction
        </h2>

        {/* Hidden file input */}
        <input
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={handleFileChange}
          id="fileUpload"
          style={{ display: "none" }}
        />

        {/* Upload */}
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
            fontWeight: 500,
            transition: "0.2s",
          }}
        >
          📂 {file ? file.name : "Choose File"}
        </label>

        {/* Buttons */}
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
                cursor: "pointer",
              }}
            >
              Download
            </button>
          )}
        </div>

        {/* Status */}
        {status && (
          <div
            style={{
              marginTop: 18,
              textAlign: "center",
              fontWeight: "bold",
              whiteSpace: "pre-line",
              color: "#93c5fd",
            }}
          >
            {status}
          </div>
        )}

        {/* Pie Chart */}
        {chartData.length > 0 && (
          <div style={{ width: "100%", height: 350, marginTop: 45 }}>
            <h3 style={{ textAlign: "center", marginBottom: 20 }}>
              Churn Distribution
            </h3>

            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={chartData}
                  dataKey="value"
                  nameKey="name"
                  outerRadius={120}
                  label
                >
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

        {/* XAI */}
        {xai.length > 0 && (
          <div
            style={{
              marginTop: 45,
              padding: "20px",
              background: "#111827",
              borderRadius: "12px",
              border: "1px solid #1f2937",
            }}
          >
            <h3 style={{ marginBottom: 12 }}>Why customers are churning</h3>
            <ul style={{ lineHeight: "1.9" }}>
              {xai.map((f, idx) => (
                <li key={idx}>
                  <b style={{ color: "#60a5fa" }}>{f.feature}</b> → Impact score:{" "}
                  {f.impact.toFixed(3)}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Table */}
        {resultData.length > 0 && (
          <div style={{ marginTop: 40, overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ background: "#1f2937" }}>
                  {Object.keys(resultData[0]).map((k) => (
                    <th
                      key={k}
                      style={{
                        padding: "10px",
                        fontWeight: "bold",
                        border: "1px solid #334155",
                      }}
                    >
                      {k}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {resultData.map((row, idx) => {
                  const isChurn = row.churn_prediction === 1;

                  return (
                    <tr
                      key={idx}
                      style={{
                        background: isChurn ? "#3f1d1d" : "#0f2f1f",
                      }}
                    >
                      {Object.values(row).map((v, i) => (
                        <td
                          key={i}
                          style={{
                            padding: "8px",
                            border: "1px solid #334155",
                            color: "#e5e7eb",
                          }}
                        >
                          {v}
                        </td>
                      ))}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default ChurnPrediction;
