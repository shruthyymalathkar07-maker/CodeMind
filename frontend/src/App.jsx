import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./hooks/useAuth.jsx";
import Welcome from "./pages/Welcome.jsx";
import Login from "./pages/Login.jsx";
import CreateAccount from "./pages/CreateAccount.jsx";
import Workspace from "./pages/Workspace.jsx";
import Repository from "./pages/Repository.jsx";
import Explorer from "./pages/Explorer.jsx";
import Chat from "./pages/Chat.jsx";
import Search from "./pages/Search.jsx";
import Dashboard from "./pages/Dashboard.jsx";

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center">Loading…</div>;
  return user ? children : <Navigate to="/login" replace />;
}
function Public({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center">Loading…</div>;
  return user ? <Navigate to="/app/repository" replace /> : children;
}
export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Public><Welcome /></Public>} />
      <Route path="/login" element={<Public><Login /></Public>} />
      <Route path="/create-account" element={<Public><CreateAccount /></Public>} />
      <Route path="/app" element={<Protected><Workspace /></Protected>}>
        <Route index element={<Navigate to="repository" replace />} />
        <Route path="repository" element={<Repository />} />
        <Route path="explorer" element={<Explorer />} />
        <Route path="chat" element={<Chat />} />
        <Route path="search" element={<Search />} />
        <Route path="dashboard" element={<Dashboard />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
