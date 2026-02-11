import { useNavigate } from "react-router-dom";

function Dashboard() {
  const navigate = useNavigate();
  const username = localStorage.getItem("username");

  const logout = () => {
    localStorage.clear();
    navigate("/");
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        width: "100vw",
        background: "linear-gradient(135deg, #0f172a, #020617)",
        // padding: "30px",
        color: "#e2e8f0",
        fontFamily: "sans-serif",
      }}
    >
      {/* HEADER */}
      <div
        style={{
          background: "#0b1220",
          padding: "18px 25px",
          borderRadius: "14px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          boxShadow: "0 8px 25px rgba(0,0,0,0.35)",
          border: "1px solid #1f2937",
        }}
      >
        <h2 style={{ margin: 0 }}>📊 Churn Analytics Dashboard</h2>

        <div style={{ display: "flex", alignItems: "center", gap: "15px" }}>
          <span>
            Welcome,{" "}
            <b style={{ color: "#60a5fa" }}>
              {username}
            </b>
          </span>

          <button
            onClick={logout}
            style={{
              padding: "8px 16px",
              background: "#ef4444",
              border: "none",
              color: "#fff",
              borderRadius: "8px",
              cursor: "pointer",
              fontWeight: "bold",
              transition: "0.2s",
            }}
          >
            Logout
          </button>
        </div>
      </div>

      {/* CARDS */}
      <div
        style={{
          marginTop: "35px",
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
          gap: "20px",
        }}
      >
        <Card
          title="Run New Prediction"
          desc="Upload customer data & detect churn"
          color="#2563eb"
          onClick={() => navigate("/predict")}
        />

        <Card
          title="View Reports"
          desc="See previous churn results"
          color="#7c3aed"
          onClick={() => navigate("/report")}
        />

        {/* <Card
          title="System Insights"
          desc="Understand churn drivers"
          color="#059669"
          onClick={() => alert("Coming soon")}
        /> */}
      </div>
    </div>
  );
}

const Card = ({ title, desc, onClick, color }) => (
  <div
    onClick={onClick}
    style={{
      background: "#0b1220",
      padding: "25px",
      borderRadius: "14px",
      cursor: "pointer",
      border: "1px solid #1f2937",
      boxShadow: "0 6px 20px rgba(0,0,0,0.3)",
      transition: "all 0.25s ease",
    }}
    onMouseEnter={(e) => {
      e.currentTarget.style.transform = "translateY(-5px)";
      e.currentTarget.style.border = `1px solid ${color}`;
      e.currentTarget.style.boxShadow = `0 10px 25px ${color}55`;
    }}
    onMouseLeave={(e) => {
      e.currentTarget.style.transform = "translateY(0px)";
      e.currentTarget.style.border = "1px solid #1f2937";
      e.currentTarget.style.boxShadow = "0 6px 20px rgba(0,0,0,0.3)";
    }}
  >
    <h3 style={{ marginBottom: "8px", color }}>{title}</h3>
    <p style={{ color: "#94a3b8", fontSize: "14px" }}>{desc}</p>
  </div>
);

export default Dashboard;
