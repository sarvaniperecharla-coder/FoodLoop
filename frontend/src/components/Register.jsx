

import { useState } from "react";
import API_BASE_URL from "../api";

function Register({ onLoginClick }) {
  const [formData, setFormData] = useState({
  full_name: "",
  email: "",
  phone: "",
  password: "",
  confirmPassword: "",
  role: "donor",
});

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  function handleChange(event) {
    const { name, value } = event.target;

    setFormData({
      ...formData,
      [name]: value,
    });
  }

  async function handleRegister(event) {
    event.preventDefault();
    if (formData.password !== formData.confirmPassword) {
  setError("Passwords do not match");
  setMessage("");
  return;
}

    setMessage("");
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/auth/register`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(formData),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Registration failed");
      }

      setMessage("Registration successful! You can now log in.");

      setFormData({
        full_name: "",
        email: "",
        phone: "",
        password: "",
        confirmPassword: "",
        role: "donor",
      });

    } catch (error) {
      setError(error.message);
    }
  }

  return (
    <div className="login-container">
      <form
  className="login-form"
  onSubmit={handleRegister}
  autoComplete="off"
>
        <h2>Create Account</h2>
        <p>Join the FoodLoop community</p>

        <label>Full Name</label>
<input
  type="text"
  name="full_name"
  placeholder="Enter your full name"
  value={formData.full_name}
  onChange={handleChange}
  autoComplete="name"
  pattern="[A-Za-z ]{2,100}"
  title="Name must contain only letters and spaces"
  required
 />

        <label>Email</label>
        <input
          type="email"
          name="email"
          placeholder="Enter your email"

          value={formData.email}
          onChange={handleChange}
          autoComplete="off"
          required
        />

        <label>Phone Number (Optional)</label>
<input
  type="tel"
  name="phone"
  placeholder="Enter 10-digit phone number"
  autoComplete="tel"
  value={formData.phone}
  onChange={(event) => {
    const value = event.target.value;

    if (/^\d{0,10}$/.test(value)) {
      setFormData({
        ...formData,
        phone: value,
      });
    }
  }}
  pattern="[0-9]{10}"
  maxLength={10}
  title="Phone number must contain exactly 10 digits"
 />

        <label>Password</label>
<input
  type="password"
  name="password"
  placeholder="Create a strong password"

  value={formData.password}
  onChange={handleChange}
  autoComplete="new-password"
  minLength={8}
  pattern="(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}"
  title="Password must contain at least 8 characters, one uppercase letter, one lowercase letter, one number and one special character"
  required
/>

        <label>Confirm Password</label>
<input
  type="password"
  name="confirmPassword"
  placeholder="Confirm your password"
  value={formData.confirmPassword}
  onChange={handleChange}
  autoComplete="new-password"
  minLength={8}
  required
/>

        <label>Register As</label>
        <select
          name="role"
          value={formData.role}
          onChange={handleChange}
        >
          <option value="donor">Food Donor</option>
          <option value="ngo">NGO</option>
          <option value="volunteer">Volunteer</option>
        </select>

        <button type="submit">Register</button>

        {message && (
          <p style={{ color: "green" }}>{message}</p>
        )}

        {error && (
          <p style={{ color: "red" }}>{error}</p>
        )}

        <p>
          Already have an account?{" "}
          <span
            onClick={onLoginClick}
            style={{ color: "#238b57", cursor: "pointer" }}
          >
            Login here
          </span>
        </p>
      </form>
    </div>
  );
}

export default Register;
