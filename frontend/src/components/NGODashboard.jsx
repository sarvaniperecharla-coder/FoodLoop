
import { useCallback, useEffect, useState } from "react";
import API_BASE_URL from "../api";

function NGODashboard({ user, onLogout }) {
  const [ngoProfile, setNgoProfile] = useState(null);
  const [profileLoading, setProfileLoading] = useState(true);
  const [profileError, setProfileError] = useState("");
  const [profileSaving, setProfileSaving] = useState(false);

  const [profileForm, setProfileForm] = useState({
    organization_name: "",
    registration_number: "",
    description: "",
    address: "",
    city: "",
    state: "",
    pincode: "",
    service_radius_km: 10,
  });

  const [donations, setDonations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [pickupRequests, setPickupRequests] = useState([]);
  const [requestsLoading, setRequestsLoading] = useState(true);
  const [requestsError] = useState("");

  const token = localStorage.getItem("access_token");



  async function fetchDonations() {
    try {
      const response = await fetch(
        `${API_BASE_URL}/donations/`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not fetch available donations."
        );
      }

      setDonations(data);
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

 const fetchPickupRequests = useCallback(async () => {
  const response = await fetch(
    `${API_BASE_URL}/pickups/my-requests`,
    {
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
}, [token]);

 useEffect(() => {
  async function loadDashboard() {
    try {
      const profileResponse = await fetch(
        `${API_BASE_URL}/ngos/profile`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const profileData = await profileResponse.json();

      if (profileResponse.status === 404) {
        setNgoProfile(null);
        return;
      }

      if (!profileResponse.ok) {
        throw new Error(
          profileData.detail || "Could not fetch NGO profile."
        );
      }

      setNgoProfile(profileData);

      const donationResponse = await fetch(
        `${API_BASE_URL}/donations/`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const donationData = await donationResponse.json();

      if (!donationResponse.ok) {
        throw new Error(
          donationData.detail || "Could not fetch donations."
        );
      }

      setDonations(donationData);

      if (profileData.verification_status === "approved") {
        const requests = await fetchPickupRequests();
        setPickupRequests(requests);
      }
    } catch (error) {
      setProfileError(error.message);
    } finally {
      setProfileLoading(false);
      setLoading(false);
      setRequestsLoading(false);
    }
  }

  loadDashboard();
}, [token,fetchPickupRequests]);

  function handleProfileChange(event) {
    const { name, value } = event.target;

    setProfileForm((currentForm) => ({
      ...currentForm,
      [name]:
        name === "service_radius_km"
          ? Number(value)
          : value,
    }));
  }

  async function handleCreateProfile(event) {
    event.preventDefault();

    setProfileSaving(true);
    setProfileError("");

    try {
      const payload = {
        ...profileForm,
        registration_number:
          profileForm.registration_number.trim() || null,
        description:
          profileForm.description.trim() || null,
      };

      const response = await fetch(
        `${API_BASE_URL}/ngos/profile`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(payload),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not create NGO profile."
        );
      }

      setNgoProfile(data);
      setProfileError("");

      alert(
        "NGO profile created successfully! Your profile is pending admin approval."
      );

      await fetchDonations();
    } catch (error) {
      setProfileError(error.message);
    } finally {
      setProfileSaving(false);
    }
  }

  async function handlePickupRequest(donationId) {
    if (ngoProfile?.verification_status !== "approved") {
      alert("Your NGO must be approved before requesting pickups.");
      return;
    }

    try {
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
        throw new Error(
          data.detail || "Failed to confirm delivery."
        );
      }

      const requests = await fetchPickupRequests();
      setPickupRequests(requests);

      alert("Delivery confirmed successfully!");
    } catch (error) {
      alert(error.message);
    }
  }

  if (profileLoading) {
    return (
      <div className="dashboard-container ngo-dashboard">
        <p>Loading NGO profile...</p>
      </div>
    );
  }

  if (profileError && !ngoProfile) {
    return (
      <div className="dashboard-container ngo-dashboard">
        <h2>NGO Dashboard</h2>

        <p className="error-message">{profileError}</p>

        <button onClick={onLogout}>Logout</button>
      </div>
    );
  }

  if (!ngoProfile) {
    return (
      <div className="dashboard-container ngo-dashboard">
        <div className="dashboard-welcome">
          <h2>Welcome, {user.full_name}!</h2>
          <p>Please complete your NGO profile to continue.</p>
          <button onClick={onLogout}>Logout</button>
        </div>

        <div className="dashboard-card">
          <h3>Create NGO Profile</h3>

          {profileError && (
            <p className="error-message">{profileError}</p>
          )}

          <form onSubmit={handleCreateProfile}>
            <label>Organization Name</label>
            <input
              type="text"
              name="organization_name"
              value={profileForm.organization_name}
              onChange={handleProfileChange}
              minLength={3}
              maxLength={150}
              required
            />

            <label>Registration Number (Optional)</label>
            <input
              type="text"
              name="registration_number"
              value={profileForm.registration_number}
              onChange={handleProfileChange}
              maxLength={100}
            />

            <label>Description</label>
            <textarea
              name="description"
              value={profileForm.description}
              onChange={handleProfileChange}
            />

            <label>Address</label>
            <input
              type="text"
              name="address"
              value={profileForm.address}
              onChange={handleProfileChange}
              minLength={5}
              required
            />

            <label>City</label>
            <input
              type="text"
              name="city"
              value={profileForm.city}
              onChange={handleProfileChange}
              minLength={2}
              required
            />

            <label>State</label>
            <input
              type="text"
              name="state"
              value={profileForm.state}
              onChange={handleProfileChange}
              minLength={2}
              required
            />

            <label>Pincode</label>
            <input
              type="text"
              name="pincode"
              value={profileForm.pincode}
              onChange={handleProfileChange}
              pattern="[0-9]{6}"
              maxLength={6}
              required
            />

            <label>Service Radius (km)</label>
            <input
              type="number"
              name="service_radius_km"
              value={profileForm.service_radius_km}
              onChange={handleProfileChange}
              min="1"
              max="100"
              required
            />

            <button type="submit" disabled={profileSaving}>
              {profileSaving
                ? "Creating Profile..."
                : "Create NGO Profile"}
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-container ngo-dashboard">
      <div className="dashboard-welcome">
        <h2>Welcome, {user.full_name}!</h2>
        <p>Manage food donations and pickup requests.</p>
        <button onClick={onLogout}>Logout</button>
      </div>

      <div className="dashboard-card">
        <h3>NGO Profile</h3>

        <p>
          <strong>Organization:</strong>{" "}
          {ngoProfile.organization_name}
        </p>

        <p>
          <strong>Address:</strong>{" "}
          {ngoProfile.address}, {ngoProfile.city},{" "}
          {ngoProfile.state} - {ngoProfile.pincode}
        </p>

        <p>
          <strong>Service Radius:</strong>{" "}
          {ngoProfile.service_radius_km} km
        </p>

        <p>
          <strong>Verification Status:</strong>{" "}
          <span className={`ngo-status-badge status-${ngoProfile.verification_status}`}>
            {ngoProfile.verification_status}
          </span>
        </p>

        {ngoProfile.verification_status === "pending" && (
          <p>
            Your NGO profile is waiting for admin approval.
            You can request pickups after your profile is approved.
          </p>
        )}

        {ngoProfile.verification_status === "rejected" && (
          <p className="error-message">
            Your NGO profile was rejected.
            {ngoProfile.rejection_reason &&
              ` Reason: ${ngoProfile.rejection_reason}`}
          </p>
        )}
      </div>

      <div className="dashboard-cards">
        <div className="dashboard-card">
          <h3>Available Donations</h3>
          <p>View food donations available for collection.</p>

          {loading && <p>Loading donations...</p>}

          {error && (
            <p className="error-message">{error}</p>
          )}

          {!loading && !error && donations.length === 0 && (
            <p>No available donations found.</p>
          )}

          {!loading &&
            !error &&
            donations.map((donation) => (
              <div className="donation-card" key={donation.id}>
                <h4>{donation.food_name}</h4>

                <p>
                  <strong>Quantity:</strong>{" "}
                  {donation.quantity} {donation.unit}
                </p>

                <p>
                  <strong>Category:</strong>{" "}
                  {donation.food_category}
                </p>

                <p>
                  <strong>Expiry Date:</strong>{" "}
                  {new Date(
                    donation.expiry_date
                  ).toLocaleString()}
                </p>

                <p>
                  <strong>Pickup Address:</strong>{" "}
                  {donation.pickup_address}
                </p>

                <button
                  onClick={() =>
                    handlePickupRequest(donation.id)
                  }
                  disabled={
                    ngoProfile.verification_status !== "approved"
                  }
                >
                  Request Pickup
                </button>
              </div>
            ))}
        </div>

        {ngoProfile.verification_status === "approved" && (
          <>
            <div className="dashboard-card">
              <h3>My Pickup Requests</h3>
              <p>Track the donations you have requested.</p>

              {requestsLoading && (
                <p>Loading pickup requests...</p>
              )}

              {requestsError && (
                <p className="error-message">
                  {requestsError}
                </p>
              )}

              {!requestsLoading &&
                !requestsError &&
                pickupRequests.length === 0 && (
                  <p>
                    You have not requested any pickups yet.
                  </p>
                )}

              {!requestsLoading &&
                !requestsError &&
                pickupRequests.map((request) => (
                  <div
                    className="donation-card"
                    key={request.id}
                  >
                    <h4>Pickup Request #{request.id}</h4>
                    <h4>{request.donation.food_name}</h4>

                    <p>
                      <strong>Quantity:</strong>{" "}
                      {request.donation.quantity}{" "}
                      {request.donation.unit}
                    </p>

                    <p>
                      <strong>Category:</strong>{" "}
                      {request.donation.food_category}
                    </p>

                    <p>
                      <strong>Expiry Date:</strong>{" "}
                      {new Date(
                        request.donation.expiry_date
                      ).toLocaleString()}
                    </p>

                    <p>
                      <strong>Pickup Address:</strong>{" "}
                      {request.donation.pickup_address}
                    </p>

                    <p>
                      <strong>Status:</strong>{" "}
                      <span
                        className={`ngo-status-badge status-${request.status}`}
                      >
                        {request.status}
                      </span>
                    </p>

                    {request.status === "picked_up" && (
                      <button
                        onClick={() =>
                          handleConfirmDelivery(request.id)
                        }
                        className="dashboard-button"
                      >
                        Confirm Delivery
                      </button>
                    )}

                    <p>
                      <strong>Requested At:</strong>{" "}
                      {new Date(
                        request.requested_at
                      ).toLocaleString()}
                    </p>
                  </div>
                ))}
            </div>

            <div className="dashboard-card">
              <h3>Completed Pickups</h3>
              <p>View successfully completed food pickups.</p>

              {pickupRequests.filter(
                (request) => request.status === "delivered"
              ).length === 0 && (
                <p>No completed pickups found.</p>
              )}

              {pickupRequests
                .filter(
                  (request) => request.status === "delivered"
                )
                .map((request) => (
                  <div
                    className="donation-card"
                    key={request.id}
                  >
                    <h4>Pickup Request #{request.id}</h4>
                    <h4>{request.donation.food_name}</h4>

                    <p>
                      <strong>Quantity:</strong>{" "}
                      {request.donation.quantity}{" "}
                      {request.donation.unit}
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
                        ? new Date(
                            request.delivered_at
                          ).toLocaleString()
                        : "Not available"}
                    </p>

                    <p>
                      <strong>Status:</strong>{" "}
                      {request.status}
                    </p>
                  </div>
                ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default NGODashboard;
