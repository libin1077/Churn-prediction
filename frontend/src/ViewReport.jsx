import { useEffect, useState } from "react";

function ViewReports() {
  const [reports, setReports] = useState([]);
  const username = localStorage.getItem("username");

  useEffect(() => {
    fetch(`http://127.0.0.1:5000/reports/${username}`)
      .then((res) => res.json())
      .then((data) => setReports(data))
      .catch(() => alert("Failed to load reports"));
  }, [username]);

  return (
    <div
      style={{
        minHeight: "100vh",
        minWidth:"100vw",
        background: "#0f172a",
        color: "#fff",
        // padding: "30px",
      }}
    >
      <h2 style={{ marginBottom: "20px" }}>📜 Previous Predictions</h2>

      {reports.length === 0 ? (
        <p>No reports found.</p>
      ) : (
        <div style={{ display: "grid", gap: "15px" }}>
          {reports.map((r, i) => (
            <div
              key={i}
              style={{
                background: "#1e293b",
                padding: "20px",
                borderRadius: "10px",
                border: "1px solid #334155",
              }}
            >
              <p><b>Date:</b> {new Date(r.date).toLocaleString()}</p>
              <p><b>Overall Churn:</b> {r.overall_churn_probability}%</p>
              <p><b>Churn:</b> {r.churn}</p>
              <p><b>Retained:</b> {r.retained}</p>

              <div style={{ marginTop: "10px" }}>
                <b>Top Factors:</b>
                <ul>
                  {r.top_features.map((f, idx) => (
                    <li key={idx}>
                      {f.feature} → {f.impact.toFixed(3)}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ViewReports;
