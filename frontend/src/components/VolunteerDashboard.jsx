
import { useEffect, useState } from "react";
import API_BASE_URL from "../api";

function VolunteerDashboard({ user, onLogout }) {
  const [availablePickups, setAvailablePickups] = useState([]);
  const [myAssignments, setMyAssignments] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
  async function fetchPickupData() {
    const token = localStorage.getItem("access_token");

    // Fetch available pickups
    try {
      const availableResponse = await fetch(
        `${API_BASE_URL}/pickups/available`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const availableData = await availableResponse.json();

      if (!availableResponse.ok) {
        throw new Error(
          availableData.detail || "Could not fetch available pickups."
        );
      }

      setAvailablePickups(availableData);
    } catch (error) {
      setError(error.message);
    }

    // Fetch assigned pickups
    try {
      const assignmentsResponse = await fetch(
        `${API_BASE_URL}/pickups/my-assignments`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const assignmentsData = await assignmentsResponse.json();

      if (!assignmentsResponse.ok) {
        throw new Error(
          assignmentsData.detail || "Could not fetch your assignments."
        );
      }

      setMyAssignments(assignmentsData);
    } catch (error) {
      setError((currentError) =>
        currentError
          ? `${currentError} ${error.message}`
          : error.message
      );
    } finally {
      setLoading(false);
    }
  }

  fetchPickupData();
}, []);


async function handleAcceptPickup(pickupId) {
  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API_BASE_URL}/pickups/${pickupId}/accept`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Could not accept this pickup."
      );
    }

    // Remove the accepted pickup from available pickups
    setAvailablePickups((currentPickups) =>
      currentPickups.filter((pickup) => pickup.id !== pickupId)
    );

    // Add the accepted pickup to my assignments
    setMyAssignments((currentAssignments) => [
      data,
      ...currentAssignments,
    ]);

    alert("Pickup accepted successfully!");

  } catch (error) {
    alert(error.message);
  }
}


async function handleMarkPickedUp(pickupId) {
  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API_BASE_URL}/pickups/${pickupId}/picked-up`,
      {
        method: "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Could not update pickup status."
      );
    }

    // Update the pickup in the assignments list
    setMyAssignments((currentAssignments) =>
      currentAssignments.map((pickup) =>
        pickup.id === pickupId ? data : pickup
      )
    );

    alert("Food pickup marked as collected successfully!");

  } catch (error) {
    alert(error.message);
  }
}



  return (
    <div className="dashboard-container volunteer-dashboard">
      <div className="dashboard-welcome">
        <div>
          <h2>Welcome, {user.full_name}!</h2>
          <p>Manage your food pickup and delivery activities.</p>
        </div>

        <button className="logout-button" onClick={onLogout}>
          Logout
        </button>
      </div>

      <div className="dashboard-cards">

<div className="dashboard-card">
  <h3>Available Pickups</h3>

  {loading && <p>Loading available pickups...</p>}

  {error && <p className="error-message">{error}</p>}

  {!loading && availablePickups.length === 0 && (
    <p>No available pickups found.</p>
  )}

  {!loading && availablePickups.map((pickup) => (
    <div className="pickup-card" key={pickup.id}>
      <h4>{pickup.donation.food_name}</h4>

      <p>
        <strong>Pickup ID:</strong> {pickup.id}
      </p>

      <p>
        <strong>Quantity:</strong>{" "}
        {pickup.donation.quantity} {pickup.donation.unit}
      </p>

      <p>
        <strong>Category:</strong>{" "}
        {pickup.donation.food_category}
      </p>

      <p>
        <strong>Pickup Address:</strong>{" "}
        {pickup.donation.pickup_address}
      </p>

      <p>
        <strong>Status:</strong> {pickup.status}
      </p>
      <button
  className="primary-button"
  onClick={() => handleAcceptPickup(pickup.id)}
>
  Accept Pickup
</button>
    </div>
  ))}
</div>



<div className="dashboard-card">
  <h3>My Assigned Pickups</h3>

  {loading && <p>Loading your assignments...</p>}

  {!loading && myAssignments.length === 0 && (
    <p>You have no assigned pickups.</p>
  )}

  {!loading && myAssignments.map((pickup) => (
    <div className="pickup-card" key={pickup.id}>
      <h4>{pickup.donation.food_name}</h4>

      <p>
        <strong>Pickup ID:</strong> {pickup.id}
      </p>

      <p>
        <strong>Quantity:</strong>{" "}
        {pickup.donation.quantity} {pickup.donation.unit}
      </p>

      <p>
        <strong>Category:</strong>{" "}
        {pickup.donation.food_category}
      </p>

      <p>
        <strong>Pickup Address:</strong>{" "}
        {pickup.donation.pickup_address}
      </p>

      <p>
        <strong>Status:</strong>{" "}
        <span className={`ngo-status-badge status-${pickup.status}`}>
          {pickup.status}
        </span>
      </p>
      {pickup.status === "assigned" && (
  <button
    className="primary-button"
    onClick={() => handleMarkPickedUp(pickup.id)}
  >
    Mark as Picked Up
  </button>
)}
    </div>
  ))}
</div>



<div className="dashboard-card">
  <h3>Pickup History</h3>

  {!loading && myAssignments.filter(
    (pickup) => pickup.status === "delivered"
  ).length === 0 && (
    <p>No completed deliveries found.</p>
  )}

  {!loading && myAssignments
    .filter((pickup) => pickup.status === "delivered")
    .map((pickup) => (
      <div className="pickup-card" key={pickup.id}>
        <h4>{pickup.donation.food_name}</h4>

        <p>
          <strong>Pickup ID:</strong> {pickup.id}
        </p>

        <p>
          <strong>Quantity:</strong>{" "}
          {pickup.donation.quantity} {pickup.donation.unit}
        </p>

        <p>
          <strong>Pickup Address:</strong>{" "}
          {pickup.donation.pickup_address}
        </p>

        <p>
          <strong>Delivered At:</strong>{" "}
          {pickup.delivered_at
            ? new Date(pickup.delivered_at).toLocaleString()
            : "Not available"}
        </p>

        <p>
          <strong>Status:</strong>{" "}
          <span className="ngo-status-badge status-delivered">
            Delivered
          </span>
        </p>
      </div>
    ))}
</div>

      </div>
    </div>
  );
}

export default VolunteerDashboard;
