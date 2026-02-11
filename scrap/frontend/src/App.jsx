import { Routes, Route, Navigate } from "react-router-dom";
import LoginPage from "./Login.jsx";
import ChurnPrediction from "./ChurnPrediction.jsx";

function App() {
  // Simple auth check using localStorage
  const isLoggedIn = localStorage.getItem("loggedIn") === "true";

  return (
    <Routes>
      <Route path="/" element={<LoginPage />} />
      <Route
        path="/predict"
        element={
          isLoggedIn ? <ChurnPrediction /> : <Navigate to="/" replace />
        }
      />
      {/* Redirect all unknown routes to login */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
