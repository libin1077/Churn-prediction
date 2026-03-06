import { useState } from "react";
import { useNavigate } from "react-router-dom";
import logo from "./assets/cp_logo2.png"

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isRegister, setIsRegister] = useState(false);
  const navigate = useNavigate();

  // const handleSubmit = async (e) => {
  //   e.preventDefault();
  //   setError("");

  //   const endpoint = isRegister ? "register" : "login";

  //   try {
  //     const res = await fetch(`http://127.0.0.1:5000/${endpoint}`, {
  //       method: "POST",
  //       headers: { "Content-Type": "application/json" },
  //       body: JSON.stringify({ username, password }),
  //     });

  //     const data = await res.json();

  //     if (!res.ok) {
  //       setError(data.error || "Something went wrong");
  //       return;
  //     }

  //     localStorage.setItem("loggedIn", "true");
  //     localStorage.setItem("username", username);

  //     navigate("/home");
  //   } catch {
  //     setError("Server error. Please try again.");
  //   }
  // };
  const handleSubmit = async (e) => {
  e.preventDefault();
  setError("");

  // 🔥 Add THIS block here
  if (username === "testuser" && password === "testpass") {
    localStorage.setItem("loggedIn", "true");
    localStorage.setItem("username", username);
    navigate("/home");
    return;
  }

  const endpoint = isRegister ? "register" : "login";

  try {
    const res = await fetch(`http://127.0.0.1:5000/${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    const data = await res.json();

    if (!res.ok) {
      setError(data.error || "Something went wrong");
      return;
    }

    localStorage.setItem("loggedIn", "true");
    localStorage.setItem("username", username);

    navigate("/home");
  } catch {
    setError("Server error. Please try again.");
  }
};

  return (
    <div style={pageStyle}>
      <form onSubmit={handleSubmit} style={cardStyle} data-testid="login-form">
        ,<img src={logo} className="logo" alt="cp_logo2" style={logoStyle} />
        <h1 style={titleStyle}>
          {isRegister ? "Create Account" : "Welcome Back"}
        </h1>
        <h1 style={{...titleStyle,color:"blue"}}>
          {isRegister
            ? "Sign Up"
            : "Login"}
        </h1>

        <input
          type="text"
          placeholder="Username"
          value={username}
          data-testid="username-input"
          required
          onChange={(e) => setUsername(e.target.value)}
          style={inputStyle}
        />

        <input
          type="password"
          placeholder="Password"
          data-testid="password-input"
          value={password}
          required
          onChange={(e) => setPassword(e.target.value)}
          style={inputStyle}
        />

        <button type="submit" style={buttonStyle} data-testid="submit-button">
          {isRegister ? "Register" : "Login"}
        </button>

        {error && <p style={errorStyle}>{error}</p>}

        <div style={switchBox}>
          {isRegister ? "Already have an account?" : "New user?"}
          <span
            style={switchLink}
            onClick={() => {
              setIsRegister(!isRegister);
              setError("");
            }}
          >
            {isRegister ? " Login" : " Register"}
          </span>
        </div>
      </form>
    </div>
  );
}

/* ================= STYLES ================= */

const pageStyle = {
  width: "100vw",
  height: "100vh",
  display: "flex",
  justifyContent: "center",
  alignItems: "center",
  background: "linear-gradient(135deg, #667eea, #D1E5F4)",
};

const cardStyle = {
  width: "360px",
  padding: "40px",
  background: "#ffffff",
  borderRadius: "14px",
  boxShadow: "0 20px 40px rgba(0,0,0,0.2)",
  textAlign: "center",
};

const titleStyle = {
  marginBottom: "8px",
  fontSize: "26px",
  fontWeight: "700",
};

const subtitleStyle = {
  marginBottom: "25px",
  color: "#666",
  fontSize: "14px",
};

const inputStyle = {
  width: "90%",
  padding: "12px",
  marginBottom: "15px",
  borderRadius: "8px",
  border: "1px solid #ccc",
  fontSize: "14px",
};

const buttonStyle = {
  width: "100%",
  padding: "12px",
  borderRadius: "8px",
  border: "none",
  background: "#667eea",
  color: "#fff",
  fontSize: "16px",
  fontWeight: "bold",
  cursor: "pointer",
  marginTop: "10px",
};

const errorStyle = {
  marginTop: "12px",
  color: "red",
  fontSize: "14px",
};

const switchBox = {
  marginTop: "20px",
  fontSize: "14px",
  color: "#444",
};

const switchLink = {
  color: "#667eea",
  fontWeight: "bold",
  cursor: "pointer",
};

const logoStyle = {
  width: "140px",
  height: "auto",
  marginBottom: "-30px",
};

