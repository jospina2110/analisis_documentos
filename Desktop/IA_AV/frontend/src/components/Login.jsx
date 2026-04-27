import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();

    try {
      const response = await api.post("/auth/login", {
        username,
        password,
      });

      console.log("LOGIN RESPONSE:", response.data);

      // ✅ Guardar token
      localStorage.setItem("token", response.data.access_token);

      // ✅ Redirigir
      navigate("/dashboard");

    } catch (error) {
      console.error("LOGIN ERROR:", error);
      alert("Credenciales inválidas");
    }
  };

  return (
    <div className="login-container">
      <h2>SmartSite Login</h2>

      <form onSubmit={handleLogin}>
        <input
          type="text"
          placeholder="Usuario"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <input
          type="password"
          placeholder="Contraseña"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button type="submit">
          Ingresar
        </button>
      </form>
    </div>
  );
}