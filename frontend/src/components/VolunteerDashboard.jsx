
import { useEffect, useState, useRef  } from "react";
import API_BASE_URL from "../api";

function VolunteerDashboard({ user, onLogout }) {
  const [availablePickups, setAvailablePickups] = useState([]);
  const [myAssignments, setMyAssignments] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [profileExists, setProfileExists] = useState(null);
  const [profileAddress, setProfileAddress] = useState("");
  const [profileCity, setProfileCity] = useState("");
  const [profileError, setProfileError] = useState("");
  const [profileLoading, setProfileLoading] = useState(false);
  const [locationStatus, setLocationStatus] = useState(
  "Waiting for location permission..."
);

const lastLocationUpdate = useRef(0);


useEffect(() => {
  async function fetchPickupData() {
    const token = localStorage.getItem("access_token");

    try {
      // Step 1: Check whether the volunteer profile exists
      try {
        const profileResponse = await fetch(
          `${API_BASE_URL}/volunteers/profile`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        const profileData = await profileResponse.json();

        if (profileResponse.status === 404) {
          setProfileExists(false);
          return;
        }

        if (!profileResponse.ok) {
          throw new Error(
            profileData.detail || "Failed to fetch volunteer profile."
          );
        }

        setProfileExists(true);
      } catch (error) {
        setError(error.message);
        return;
      }

      // Step 2: Fetch available pickups independently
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

        if (availableResponse.status === 403) {
          // An unavailable volunteer cannot accept new pickups.
          setAvailablePickups([]);
        } else if (!availableResponse.ok) {
          throw new Error(
            availableData.detail || "Failed to fetch available pickups."
          );
        } else {
          setAvailablePickups(availableData);
        }
      } catch (error) {
        setError(error.message);
      }

      // Step 3: Fetch assigned pickups independently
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
            assignmentsData.detail || "Failed to fetch assigned pickups."
          );
        }

        setMyAssignments(assignmentsData);
      } catch (error) {
        setError((currentError) =>
          currentError
            ? `${currentError} ${error.message}`
            : error.message
        );
      }
    } finally {
      setLoading(false);
    }
  }

  fetchPickupData();
}, []);

useEffect(() => {
  // Start tracking only after the volunteer profile exists
  if (profileExists !== true) {
    return;
  }

  // Check browser GPS support
  if (!navigator.geolocation) {
  return;
}

  const token = localStorage.getItem("access_token");

  async function updateLocation(position) {
    const now = Date.now();

    // Avoid sending location updates more frequently than every 30 seconds
    if (now - lastLocationUpdate.current < 30000) {
      return;
    }

    lastLocationUpdate.current = now;

    try {
      const response = await fetch(
        `${API_BASE_URL}/volunteers/location`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not update your location."
        );
      }

      setLocationStatus("Your current location is being tracked.");
    } catch (error) {
      setLocationStatus(error.message);
      lastLocationUpdate.current = 0;
    }
  }

  function handleLocationError(error) {
    if (error.code === 1) {
      setLocationStatus("Location permission denied. Please enable location access.");
    } else if (error.code === 2) {
      setLocationStatus("Your current location is unavailable.");
    } else if (error.code === 3) {
      setLocationStatus("Location request timed out. Trying again...");
    }
  }

  const watchId = navigator.geolocation.watchPosition(
    updateLocation,
    handleLocationError,
    {
      enableHighAccuracy: true,
      maximumAge: 10000,
      timeout: 15000,
    }
  );

  // Stop tracking when the dashboard component unmounts
  return () => {
    navigator.geolocation.clearWatch(watchId);
  };
}, [profileExists]);



async function handleCreateVolunteerProfile(event) {
  event.preventDefault();

  setProfileError("");
  setProfileLoading(true);

  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API_BASE_URL}/volunteers/profile`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          address: profileAddress,
          city: profileCity,
        }),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Could not create volunteer profile."
      );
    }

    setProfileExists(true);
    alert("Volunteer profile created successfully!");

    // Fetch available pickups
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

    // Fetch assigned pickups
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
    setProfileError(error.message);

  } finally {
    setProfileLoading(false);
  }
}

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

function navigateToAddress(address) {
  if (!address || !address.trim()) {
    alert("Address is not available.");
    return;
  }

  const mapsUrl = `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(address)}&travelmode=driving`;
  window.open(mapsUrl, "_blank", "noopener,noreferrer");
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


if (profileExists === false) {
  return (
    <div className="dashboard-container volunteer-dashboard">
      <div className="dashboard-card">
        <h2>Complete Your Volunteer Profile</h2>

        <p>
          Please provide your location details to start
          accepting food pickups.
        </p>

        <form onSubmit={handleCreateVolunteerProfile}>

          <div className="form-group">
            <label>Address</label>
            <input
              type="text"
              value={profileAddress}
              onChange={(e) => setProfileAddress(e.target.value)}
              placeholder="Enter your address"
              required
              minLength={5}
              maxLength={500}
            />
          </div>

          <div className="form-group">
            <label>City</label>
            <input
              type="text"
              value={profileCity}
              onChange={(e) => setProfileCity(e.target.value)}
              placeholder="Enter your city"
              required
              minLength={2}
              maxLength={100}
            />
          </div>

          {profileError && (
            <p className="error-message">{profileError}</p>
          )}

          <button
            type="submit"
            className="primary-button"
            disabled={profileLoading}
          >
            {profileLoading
              ? "Creating Profile..."
              : "Create Volunteer Profile"}
          </button>

        </form>
      </div>
    </div>
  );
}




  return (
    <div className="dashboard-container volunteer-dashboard">
      <div className="dashboard-welcome">
        <div>
          <h2>Welcome, {user.full_name}!</h2>
          <p>Manage your food pickup and delivery activities.</p>
          <p className="location-status">
  <strong>Location:</strong>{" "}
  {!navigator.geolocation
    ? "Geolocation is not supported by this browser."
    : locationStatus}
</p>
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

  {!loading && myAssignments.map((pickup) => {
    const ngoAddress = pickup.ngo
      ? [
          pickup.ngo.address,
          pickup.ngo.city,
          pickup.ngo.state,
          pickup.ngo.pincode,
        ]
          .filter(Boolean)
          .join(", ")
      : "";

    return (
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
          <strong>Status:</strong>{" "}
          <span className={`ngo-status-badge status-${pickup.status}`}>
            {pickup.status}
          </span>
        </p>

        {pickup.status === "assigned" && (
          <>
            <p>
              <strong>Pickup Address:</strong>{" "}
              {pickup.donation.pickup_address}
            </p>

            <button
              className="primary-button"
              onClick={() =>
                navigateToAddress(pickup.donation.pickup_address)
              }
            >
              Navigate to Pickup
            </button>

            <button
              className="primary-button"
              onClick={() => handleMarkPickedUp(pickup.id)}
            >
              Mark as Picked Up
            </button>
          </>
        )}

        {pickup.status === "picked_up" && (
          <>
            <p>
              <strong>NGO Delivery Address:</strong>{" "}
              {ngoAddress || "NGO address is not available."}
            </p>

            <button
              className="primary-button"
              disabled={!ngoAddress}
              onClick={() => navigateToAddress(ngoAddress)}
            >
              Navigate to NGO
            </button>
          </>
        )}
      </div>
    );
  })}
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
