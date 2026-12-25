

import { useEffect, useState } from "react";
import API_BASE_URL from "../api";

function NGODashboard({ user, onLogout }) {
  const [donations, setDonations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [pickupRequests, setPickupRequests] = useState([]);
const [requestsLoading, setRequestsLoading] = useState(true);
const [requestsError, setRequestsError] = useState("");

    async function fetchPickupRequests() {
  const token = localStorage.getItem("access_token");

  const response = await fetch(
    `${API_BASE_URL}/pickups/my-requests`,
    {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Could not fetch pickup requests."
    );
  }

  return data;
}



  useEffect(() => {
    async function fetchDonations() {
      try {
        const token = localStorage.getItem("access_token");

        const response = await fetch(
          `${API_BASE_URL}/donations/`,

          {
            method: "GET",
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error("Could not fetch available donations.");
        }

        setDonations(data);
      } catch (error) {
        setError(error.message);
      } finally {
        setLoading(false);
      }
    }

   fetchDonations();

fetchPickupRequests()
  .then((data) => {
    setPickupRequests(data);
  })
  .catch((error) => {
    setRequestsError(error.message);
  })
  .finally(() => {
    setRequestsLoading(false);
  });
  }, []);


  async function handlePickupRequest(donationId) {
    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `${API_BASE_URL}/pickups/request`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            donation_id: donationId,
            notes: "",
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not request food pickup."
        );
      }

      setDonations((currentDonations) =>
        currentDonations.filter(
          (donation) => donation.id !== donationId
        )
      );

      const requests = await fetchPickupRequests();
setPickupRequests(requests);

      alert("Pickup requested successfully!");
    } catch (error) {
      alert(error.message);
    }
  }

  async function handleConfirmDelivery(pickupId) {
  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API_BASE_URL}/pickups/${pickupId}/delivered`,
      {
        method: "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Failed to confirm delivery");
    }

    await fetchPickupRequests();

    alert("Delivery confirmed successfully!");
  } catch (error) {
    alert(error.message);
  }
}

  return (
    <div className="dashboard-container ngo-dashboard">
      <div className="dashboard-welcome">
        <h2>Welcome, {user.full_name}!</h2>
        <p>Manage food donations and pickup requests.</p>
        <button onClick={onLogout}>Logout</button>
      </div>

      <div className="dashboard-cards">
        <div className="dashboard-card">
          <h3>Available Donations</h3>
          <p>View food donations available for collection.</p>

          {loading && <p>Loading donations...</p>}

          {error && <p className="error-message">{error}</p>}

          {!loading && !error && donations.length === 0 && (
            <p>No available donations found.</p>
          )}

          {!loading &&
            !error &&
            donations.map((donation) => (
              <div className="donation-card" key={donation.id}>
                <h4>{donation.food_name}</h4>

                <p>
                  <strong>Quantity:</strong> {donation.quantity}{" "}
                  {donation.unit}
                </p>

                <p>
                  <strong>Category:</strong> {donation.food_category}
                </p>

                <p>
                  <strong>Expiry Date:</strong>{" "}
                  {new Date(donation.expiry_date).toLocaleString()}
                </p>

                <p>
                  <strong>Pickup Address:</strong>{" "}
                  {donation.pickup_address}
                </p>

                <button
                  onClick={() => handlePickupRequest(donation.id)}
                >
                  Request Pickup
                </button>
              </div>
            ))}
        </div>

        <div className="dashboard-card">
  <h3>My Pickup Requests</h3>
  <p>Track the donations you have requested.</p>

  {requestsLoading && <p>Loading pickup requests...</p>}

  {requestsError && (
    <p className="error-message">{requestsError}</p>
  )}

  {!requestsLoading &&
    !requestsError &&
    pickupRequests.length === 0 && (
      <p>You have not requested any pickups yet.</p>
    )}

  {!requestsLoading &&
    !requestsError &&
    pickupRequests.map((request) => (
      <div className="donation-card" key={request.id}>
        <h4>Pickup Request #{request.id}</h4>

        <h4>{request.donation.food_name}</h4>

<p>
  <strong>Quantity:</strong> {request.donation.quantity}{" "}
  {request.donation.unit}
</p>

<p>
  <strong>Category:</strong> {request.donation.food_category}
</p>

<p>
  <strong>Expiry Date:</strong>{" "}
  {new Date(request.donation.expiry_date).toLocaleString()}
</p>

<p>
  <strong>Pickup Address:</strong>{" "}
  {request.donation.pickup_address}
</p>

<p>
  <strong>Status:</strong>{" "}
  <span className={`ngo-status-badge status-${request.status}`}>
    {request.status}
  </span>
  {request.status === "picked_up" && (
  <button
    onClick={() => handleConfirmDelivery(request.id)}
    className="dashboard-button"
  >
    Confirm Delivery
  </button>
)}
</p>

        <p>
          <strong>Requested At:</strong>{" "}
          {new Date(request.requested_at).toLocaleString()}
        </p>
      </div>
    ))}
</div>

        <div className="dashboard-card">
  <h3>Completed Pickups</h3>
  <p>View successfully completed food pickups.</p>

  {requestsLoading && <p>Loading completed pickups...</p>}

  {requestsError && (
    <p className="error-message">{requestsError}</p>
  )}

  {!requestsLoading &&
    !requestsError &&
    pickupRequests.filter(
      (request) => request.status === "delivered"
    ).length === 0 && (
      <p>No completed pickups found.</p>
    )}

  {!requestsLoading &&
    !requestsError &&
    pickupRequests
      .filter((request) => request.status === "delivered")
      .map((request) => (
        <div className="donation-card" key={request.id}>
          <h4>Pickup Request #{request.id}</h4>

          <h4>{request.donation.food_name}</h4>

          <p>
            <strong>Quantity:</strong>{" "}
            {request.donation.quantity} {request.donation.unit}
          </p>

          <p>
            <strong>Category:</strong>{" "}
            {request.donation.food_category}
          </p>

          <p>
            <strong>Pickup Address:</strong>{" "}
            {request.donation.pickup_address}
          </p>

          <p>
            <strong>Delivered At:</strong>{" "}
            {request.delivered_at
              ? new Date(request.delivered_at).toLocaleString()
              : "Not available"}
          </p>

          <p>
            <strong>Status:</strong> {request.status}
          </p>
        </div>
      ))}
</div>
      </div>
    </div>
  );
}

export default NGODashboard;
