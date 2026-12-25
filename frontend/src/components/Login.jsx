


import { useState } from "react";
import API_BASE_URL from "../api";

function Login({ onRegisterClick, onLoginSuccess}) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function handleLogin(event) {
    event.preventDefault();
     console.log("Login button clicked");

    setMessage("");
    setError("");

    const formData = new URLSearchParams();

    formData.append("username", email);
    formData.append("password", password);

    try {
      // Step 1: Authenticate the user
      const response = await fetch(
        `${API_BASE_URL}/auth/login`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
          },
          body: formData,
        }
      );

      const data = await response.json();
      console.log("Login response:", data);
console.log("Received token:", data.access_token);

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      // Step 2: Store the JWT token
      localStorage.setItem("access_token", data.access_token);

      // Step 3: Retrieve the user's profile
      const profileResponse = await fetch(
        `${API_BASE_URL}/auth/me`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${data.access_token}`,
          },
        }
      );

      const userData = await profileResponse.json();
      console.log("Profile response:", userData);

      if (!profileResponse.ok) {
        throw new Error(
          userData.detail || "Unable to retrieve user profile"
        );
      }

      // Step 4: Display user information
      console.log("Logged-in user:", userData);

onLoginSuccess(userData);
    } catch (error) {
      localStorage.removeItem("access_token");
      setError(error.message);
    }
  }

  return (
    <div className="login-container">
      <form className="login-form" onSubmit={handleLogin}>
        <h2>Welcome Back</h2>
        <p>Login to your FoodLoop account</p>

        <label>Email</label>
        <input
          type="email"
          placeholder="Enter your email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          required
          autoComplete="off"
        />

        <label>Password</label>
        <input
          type="password"
          placeholder="Enter your password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          required
          autoComplete="new-password"
        />

        <button type="submit">Login</button>

        {message && (
          <p style={{ color: "green" }}>{message}</p>
        )}

        {error && (
          <p style={{ color: "red" }}>{error}</p>
        )}

        <p>
          Don't have an account?{" "}
          <span
            onClick={onRegisterClick}
            style={{ color: "#238b57", cursor: "pointer" }}
          >
            Register here
          </span>
        </p>
      </form>
    </div>
  );
}

export default Login;
