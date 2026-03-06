import { Routes, Route, Navigate } from "react-router-dom";
import LoginPage from "./Login.jsx";
import ChurnPrediction from "./ChurnPrediction.jsx";
import Dashboard from "./Dashboard.jsx";
import ViewReport from "./ViewReport.jsx";

function App() {
  // Simple auth check using localStorage
  const isLoggedIn = localStorage.getItem("loggedIn") === "true";

  return (
    <Routes>
      <Route path="/" element={<LoginPage />} />
      <Route path="/home" element={<Dashboard />} />
      <Route path="/report" element={<ViewReport />} />
      <Route path="/predict" element={<ChurnPrediction />} />
      {/* <Route
        path="/home"
        element={
          isLoggedIn ? <Dashboard /> : <Navigate to="/" replace />
        }
      />
      <Route
        path="/predict"
        element={
          isLoggedIn ? <ChurnPrediction /> : <Navigate to="/" replace />
        }
      />
      <Route
        path="/report"
        element={
          isLoggedIn ? <ViewReport /> : <Navigate to="/" replace />
        }
      />
      {/* Redirect all unknown routes to login */}
      {/* <Route path="*" element={<Navigate to="/" replace />} />  */}
    </Routes>
  );
}

export default App;
