import React, { useState } from "react";

function ChurnPrediction() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [resultData, setResultData] = useState([]);
  const [xai, setXai] = useState([]);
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

    setStatus("Processing...");
    setXai([]);
    setShowDownload(false);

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
        width: "100vw",
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        background: "#f0f2f5",
        padding: "20px",
      }}
    >
      {/* Main Card */}
      <div
        style={{
          width: "100%",
          maxWidth: "900px",
          background: "#ffffff",
          padding: "30px",
          borderRadius: "14px",
          boxShadow: "0 10px 25px rgba(0,0,0,0.1)",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          color: "#111",
        }}
      >
        <h2 style={{ marginBottom: "10px" }}>
          Customer Churn Prediction System
        </h2>

        {/* <input
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={handleFileChange}
          style={{ margin: "20px 0" }}
        /> */}
        {/* Hidden file input */}
        <input
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={handleFileChange}
          id="fileUpload"
          style={{ display: "none" }}
        />

        {/* Styled upload box */}
        <label
          htmlFor="fileUpload"
          style={{
            margin: "20px 0",
            padding: "18px 25px",
            border: "2px dashed #444",
            borderRadius: "10px",
            cursor: "pointer",
            background: "#fafafa",
            textAlign: "center",
            minWidth: "280px",
            transition: "all 0.2s ease",
            fontWeight: 500,
          }}
          onMouseEnter={(e) => (e.currentTarget.style.background = "#f2f2f2")}
          onMouseLeave={(e) => (e.currentTarget.style.background = "#fafafa")}
        >
          📂 {file ? file.name : "Choose File"}
        </label>


        <div style={{ display: "flex", gap: "12px" }}>
          <button
            onClick={upload}
            style={{
              padding: "10px 22px",
              cursor: "pointer",
              background: "#111",
              color: "#fff",
              border: "none",
              borderRadius: "6px",
            }}
          >
            Predict Churn
          </button>

          {showDownload && (
            <button
              onClick={download}
              style={{
                padding: "10px 22px",
                cursor: "pointer",
                background: "#444",
                color: "#fff",
                border: "none",
                borderRadius: "6px",
              }}
            >
              Download CSV
            </button>
          )}
        </div>

        <div
          style={{
            marginTop: "15px",
            fontSize: "16px",
            whiteSpace: "pre-line",
            textAlign: "center",
            color: "#222",
            fontWeight: 500,
          }}
        >
          {status}
        </div>

        {/* XAI Section */}
        {xai.length > 0 && (
          <div
            style={{
              marginTop: "25px",
              padding: "16px",
              background: "#eef3ff",
              borderRadius: "10px",
              width: "100%",
              border: "1px solid #ccd",
              color: "#111",
            }}
          >
            <h3 style={{ marginBottom: "10px" }}>
              Why customers are churning (Top Factors)
            </h3>
            <ul>
              {xai.map((f, idx) => (
                <li key={idx}>
                  <b>{f.feature}</b> → Impact score: {f.impact.toFixed(3)}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Table Section */}
        {resultData.length > 0 && (
          <div
            style={{
              marginTop: "25px",
              width: "100%",
              overflowX: "auto",
            }}
          >
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  {Object.keys(resultData[0]).map((k) => (
                    <th
                      key={k}
                      style={{
                        border: "1px solid #aaa",
                        padding: "8px",
                        background: "#f2f2f2",
                        color: "#111",
                      }}
                    >
                      {k}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {resultData.map((row, idx) => {
                  const color =
                    row.churn_prediction === 1 ? "#ffcccc" : "#ccffcc";

                  return (
                    <tr key={idx} style={{ background: color }}>
                      {Object.values(row).map((v, i) => (
                        <td
                          key={i}
                          style={{
                            border: "1px solid #aaa",
                            padding: "8px",
                            color: "#111",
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
