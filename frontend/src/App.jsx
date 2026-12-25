

import { useState } from "react";
import "./App.css";
import Login from "./components/Login";
import Register from "./components/Register";
import DonorDashboard from "./components/DonorDashboard";
import NGODashboard from "./components/NGODashboard";
import VolunteerDashboard from "./components/VolunteerDashboard";

function App() {
  const [showLogin, setShowLogin] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [loggedInUser, setLoggedInUser] = useState(null);
 const handleLogout = () => {
  localStorage.removeItem("access_token");

  setLoggedInUser(null);
  setShowLogin(false);
  setShowRegister(false);
};
  return (
    <div className="app">
      <header className="navbar">
        <h1 className="logo">FoodLoop</h1>

        <nav>
          <a
  href="#home"
  onClick={() => {
    setShowLogin(false);
    setShowRegister(false);
  }}
>
  Home
</a>

          <a href="#about">About</a>
          <a href="#features">Features</a>

         {loggedInUser ? (
  <>
    <span className="nav-user">
      {loggedInUser.role.toUpperCase()}
    </span>

    <button
      className="login-button"
      onClick={handleLogout}
    >
      Logout
    </button>
  </>
) : (
  <>
    <button
      className="login-button"
      onClick={() => setShowLogin(true)}
    >
      Login
    </button>

    <button
      className="login-button"
      onClick={() => {
        setShowLogin(false);
        setShowRegister(true);
      }}
    >
      Register
    </button>
  </>
)}
        </nav>
      </header>
{loggedInUser && loggedInUser.role === "donor" ? (
  <DonorDashboard
    user={loggedInUser}
    onLogout={handleLogout}
  />
) : loggedInUser && loggedInUser.role === "ngo" ? (
  <NGODashboard
    user={loggedInUser}
    onLogout={handleLogout}
  />
) : loggedInUser && loggedInUser.role === "volunteer" ? (
  <VolunteerDashboard
    user={loggedInUser}
    onLogout={handleLogout}
  />
) : showLogin ? (
  <Login
    onLoginSuccess={(userData) => {
      setLoggedInUser(userData);
    }}
    onRegisterClick={() => {
      setShowLogin(false);
      setShowRegister(true);
    }}
  />
) : showRegister ? (
  <Register
    onLoginClick={() => {
      setShowRegister(false);
      setShowLogin(true);
    }}
  />
) : (
  <main>
          <section className="hero" id="home">
            <div className="hero-content">
              <h2>Reducing Food Waste, One Meal at a Time</h2>

              <p>
                FoodLoop connects food donors with NGOs and volunteers
                to redistribute surplus food to people who need it.
              </p>

              <button
                className="primary-button"
                onClick={() => setShowLogin(true)}
              >
                Get Started
              </button>
            </div>
          </section>

          <section className="features" id="features">
            <h2>How FoodLoop Works</h2>

            <div className="feature-container">
              <div className="feature-card">
                <h3>Food Donors</h3>
                <p>
                  Restaurants and individuals can share their
                  surplus food with communities.
                </p>
              </div>

              <div className="feature-card">
                <h3>NGOs</h3>
                <p>
                  NGOs can discover available food donations
                  and request pickups.
                </p>
              </div>

              <div className="feature-card">
                <h3>Volunteers</h3>
                <p>
                  Volunteers can help collect and deliver
                  donated food.
                </p>
              </div>
            </div>
          </section>
        </main>
      )}
      <footer className="app-footer">
  <p>
    Geocoding data provided by{" "}
    <a
      href="https://www.openstreetmap.org/copyright"
      target="_blank"
      rel="noopener noreferrer"
    >
      OpenStreetMap contributors
    </a>
    .
  </p>
</footer>
    </div>
  );
}

export default App;
