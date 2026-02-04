import React, { useState } from "react";
import { login, register } from "../api/client";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function handleLogin(e) {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      window.location.href = "/maker";
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleRegister(e) {
    e.preventDefault();
    setError("");
    try {
      await register(email, password);
      setMessage("Account created. Please log in.");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="auth-card">
      <h1>Welcome to EOEX Publishing</h1>
      <p>Sign in or create an account to manage flipbooks.</p>
      <div className="alert success">
        Demo user: demo@eoex.pub · Password: secret
      </div>
      {error && <div className="alert error">{error}</div>}
      {message && <div className="alert success">{message}</div>}
      <form className="form auth-form" onSubmit={handleLogin}>
        <label className="form-label">
          Email
          <input value={email} onChange={(e) => setEmail(e.target.value)} required />
        </label>
        <label className="form-label">
          Password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        <div className="form-actions auth-actions">
          <button type="submit">Login</button>
          <button type="button" className="secondary" onClick={handleRegister}>
            Register
          </button>
        </div>
      </form>
    </div>
  );
}
