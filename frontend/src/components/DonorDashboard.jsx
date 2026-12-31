import { useEffect, useState } from "react";
import API_BASE_URL from "../api";
const initialFormData = {
  food_name: "",
  description: "",
  quantity: "",
  unit: "",
  food_category: "",
  expiry_date: "",
  house_building: "",
  street: "",
  locality: "",
  city: "",
  state: "",
  pincode: "",
};

function DonorDashboard({ user, onLogout }) {
  const [showDonationForm, setShowDonationForm] = useState(false);

  const [formData, setFormData] = useState(initialFormData);
  const [isEditing, setIsEditing] = useState(false);
const [editingDonationId, setEditingDonationId] = useState(null);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // My Donations states
  const [donations, setDonations] = useState([]);
  const [showMyDonations, setShowMyDonations] = useState(false);
  const [donationsLoading, setDonationsLoading] = useState(false);
  const [showDeliveredDonations, setShowDeliveredDonations] = useState(false);
  const [donationsError, setDonationsError] = useState("");
  const [originalPickupAddress, setOriginalPickupAddress] = useState("");
  useEffect(() => {
  async function loadDonations() {
    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `${API_BASE_URL}/donations/my`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error("Could not fetch donation statistics.");
      }

      setDonations(data);

    } catch (error) {
      setDonationsError(error.message);
    }
  }

  loadDonations();
}, []);

  function handleChange(event) {
    const { name, value } = event.target;

    setFormData({
      ...formData,
      [name]: value,
    });
  }

  // Fetch donations belonging to the logged-in donor
async function fetchMyDonations(openSection = true) {
  if (openSection) {
    setShowMyDonations(true);
    setShowDonationForm(false);
  }

  setDonationsLoading(true);
  setDonationsError("");

  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API_BASE_URL}/donations/my`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error("Could not fetch donations.");
    }

    setDonations(data);

  } catch (error) {
    setDonationsError(error.message);

  } finally {
    setDonationsLoading(false);
  }
}


function handleEditDonation(donation) {

const addressParts = donation.pickup_address
  .split(",")
  .map((part) => part.trim());

let house_building = "";
let street = "";
let locality = "";
let city = "";
let state = "";
let pincode = "";

if (addressParts.length === 7) {
  house_building = addressParts.slice(0, 2).join(", ");
  street = addressParts[2];
  locality = addressParts[3];
  city = addressParts[4];
  state = addressParts[5];
  pincode = addressParts[6];

} else if (addressParts.length >= 8) {
  house_building = addressParts[0];
  street = addressParts[1];
  locality = addressParts.slice(2, -3).join(", ");
  city = addressParts[addressParts.length - 3];
  state = addressParts[addressParts.length - 2];
  pincode = addressParts[addressParts.length - 1];

} else if (addressParts.length === 6) {
  [
    house_building,
    street,
    locality,
    city,
    state,
    pincode,
  ] = addressParts;

} else if (addressParts.length === 5) {
  [
    house_building,
    street,
    locality,
    city,
    state,
  ] = addressParts;

} else if (addressParts.length === 4) {
  [
    house_building,
    street,
    locality,
    city,
  ] = addressParts;

} else if (addressParts.length === 3) {
  [
    locality,
    city,
    state,
  ] = addressParts;

} else if (addressParts.length === 2) {
  locality = addressParts[0];
  city = addressParts[1];

} else if (addressParts.length === 1) {
  locality = addressParts[0];
}


  setFormData({
    food_name: donation.food_name,
    description: donation.description || "",
    quantity: donation.quantity,
    unit: donation.unit,
    food_category: donation.food_category,

    expiry_date: new Date(donation.expiry_date)
      .toISOString()
      .slice(0, 16),

    house_building,
    street,
    locality,
    city,
    state,
    pincode,
  });

  setEditingDonationId(donation.id);
  setOriginalPickupAddress(donation.pickup_address);
  setIsEditing(true);

  setShowDonationForm(true);
  setShowMyDonations(false);
  setShowDeliveredDonations(false);

  setMessage("");
  setError("");
}



  const handleDeleteDonation = async (donationId) => {
  const confirmDelete = window.confirm(
    "Are you sure you want to delete this donation?"
  );

  if (!confirmDelete) {
    return;
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/donations/${donationId}`,
      {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${localStorage.getItem("access_token")}`,
        },
      }
    );

    if (!response.ok) {
      throw new Error("Failed to delete donation.");
    }

    alert("Donation deleted successfully!");

    fetchMyDonations();

  } catch (error) {
    alert(error.message);
  }
};

  async function handleSubmit(event) {
  event.preventDefault();

  setMessage("");
  setError("");

  setLoading(true);

  try {
    const token = localStorage.getItem("access_token");

    // Build the current pickup address.
    const currentPickupAddress = [
      formData.house_building,
      formData.street,
      formData.locality,
      formData.city,
      formData.state,
      formData.pincode,
    ]
      .filter((value) => value.trim() !== "")
      .join(", ");

    // Normalize address spacing before comparing.
    const normalizeAddress = (address) =>
      address.split(",").map((part) => part.trim()).join(", ");

    // Prepare donation details.
    const donationData = {
      food_name: formData.food_name,
      description: formData.description.trim() || null,
      quantity: formData.quantity,
      unit: formData.unit,
      food_category: formData.food_category,
      expiry_date: new Date(formData.expiry_date)
        .toISOString()
        .slice(0, 19),
    };

    // Include address information when creating a donation.
    if (!isEditing) {
      donationData.pickup_address = currentPickupAddress;

      donationData.locality = [
        formData.locality,
        formData.state,
      ]
        .filter((value) => value.trim() !== "")
        .join(", ");
    }

    // Include address information only when it has actually changed.
    if (
      isEditing &&
      normalizeAddress(currentPickupAddress) !==
        normalizeAddress(originalPickupAddress)
    ) {
      donationData.pickup_address = currentPickupAddress;

      donationData.locality = [
        formData.locality,
        formData.state,
      ]
        .filter((value) => value.trim() !== "")
        .join(", ");
    }

    // Send the request to the backend.
    const response = await fetch(
      isEditing
        ? `${API_BASE_URL}/donations/${editingDonationId}`
        : `${API_BASE_URL}/donations/`,
      {
        method: isEditing ? "PATCH" : "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(donationData),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Could not create donation"
      );
    }

    setMessage(
      isEditing
        ? "Donation updated successfully!"
        : "Donation created successfully!"
    );

    setTimeout(() => {
      setMessage("");
    }, 3000);

    setFormData(initialFormData);

    setIsEditing(false);
    setEditingDonationId(null);
    setOriginalPickupAddress("");

    await fetchMyDonations(false);
  } catch (error) {
    setError(error.message);
  } finally {
    setLoading(false);
  }
}

  return (
    <div className="dashboard-container">

  <h1>Donor Dashboard</h1>

  {/* WELCOME SECTION */}
  <div className="welcome-section">

    <h2>Welcome, {user.full_name}!</h2>

    <p>
      <strong>Email:</strong> {user.email}
    </p>

    <p>
      <strong>Role:</strong> {user.role}
    </p>

    <p>
      Thank you for helping reduce food waste through FoodLoop.
    </p>

  </div>

  {/* DASHBOARD STATISTICS */}
<div className="dashboard-stats">

  <div className="stat-card">
    <h3>Total Donations</h3>
    <p>{donations.length}</p>
  </div>

  <div className="stat-card">
    <h3>Available Donations</h3>
    <p>
      {donations.filter(
        (donation) => donation.status === "available"
      ).length}
    </p>
  </div>

  <div className="stat-card">
    <h3>Delivered Donations</h3>
    <p>
      {donations.filter(
        (donation) => donation.status === "delivered"
      ).length}
    </p>
  </div>

</div>

  {/* LOGOUT BUTTON */}
  <button onClick={onLogout}>
    Logout
  </button>

  {/* DASHBOARD CARDS */}
  <div className="dashboard-cards">

    {/* MY DONATIONS */}
    <div className="dashboard-card">

      <h3>My Donations</h3>

      <p>View all your food donations.</p>

      <button
  onClick={() => {
    setShowDeliveredDonations(false);
    fetchMyDonations();
  }}
>
  View My Donations
</button>

    </div>

    {/* CREATE DONATION */}
    <div className="dashboard-card">

      <h3>{isEditing ? "Edit Donation" : "Create Donation"}</h3>

      <p>Share surplus food with people in need.</p>

      <button
        onClick={() => {
          setShowDonationForm(true);
          setShowMyDonations(false);
          setMessage("");
          setError("");
        }}
      >
        Create Donation
      </button>

    </div>

        <div className="dashboard-card">
  <h3>Delivered Donations</h3>

  <p>View successfully delivered donations.</p>

  <button
    onClick={() => {
      setShowDeliveredDonations(true);
      fetchMyDonations();
    }}
  >
    View Delivered Donations
  </button>
</div>

      </div>

      {message && (
        <p style={{ color: "green" }}>{message}</p>
      )}

      {error && (
        <p style={{ color: "red" }}>{error}</p>
      )}

      {/* MY DONATIONS SECTION */}

      {showMyDonations && (
        <div className="donation-list-container">

         <h2>
  {showDeliveredDonations ? "Delivered Donations" : "My Donations"}
</h2>

<button
  onClick={() => {
    setShowMyDonations(false);
    setShowDeliveredDonations(false);
    setShowDonationForm(false);
  }}
>
  Back to Dashboard
</button>

          {donationsLoading && (
            <p>Loading your donations...</p>
          )}

          {donationsError && (
            <p style={{ color: "red" }}>
              {donationsError}
            </p>
          )}

          {!donationsLoading &&
            !donationsError &&
            donations.length === 0 && (
              <p>You haven't created any donations yet.</p>
            )}

            {!donationsLoading &&
  !donationsError &&
  showDeliveredDonations &&
  donations.filter((donation) => donation.status === "delivered").length === 0 && (
    <p>No delivered donations found.</p>
  )}

          {!donationsLoading &&
            !donationsError &&
           donations
             .filter((donation) =>
    !showDeliveredDonations || donation.status === "delivered"
  )
  .map((donation) => (
    <div
      className="donation-card"
      key={donation.id}
    >
                <h3>{donation.food_name}</h3>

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
                  {new Date(donation.expiry_date).toLocaleString()}
                </p>

                <p>
                  <strong>Pickup Address:</strong>{" "}
                  {donation.pickup_address}
                </p>

                <p>
  <strong>Status:</strong>{" "}

  <span
    className={`status-badge ${donation.status}`}
  >
    {donation.status.charAt(0).toUpperCase() +
      donation.status.slice(1)}
  </span>
</p>

                <p>
                  <strong>Donation ID:</strong>{" "}
                  {donation.id}
                </p>

                {donation.status === "available" && (
  <>
    <button
      onClick={() => handleEditDonation(donation)}
    >
      Edit Donation
    </button>

    <button
      onClick={() => handleDeleteDonation(donation.id)}
    >
      Delete Donation
    </button>
  </>
)}
              </div>
            ))}

          <button
            onClick={fetchMyDonations}
            disabled={donationsLoading}
          >
            Refresh Donations
          </button>

        </div>
      )}

      {/* CREATE DONATION FORM */}

      {showDonationForm && (
        <div className="donation-form-container">

          <h2>Create a Food Donation</h2>

          <form onSubmit={handleSubmit}>

            <label>Food Name</label>
            <input
              type="text"
              name="food_name"
              placeholder="Enter food name"
              value={formData.food_name}
              onChange={handleChange}
              minLength={2}
              maxLength={100}
              required
            />

            <label>Description</label>
            <textarea
              name="description"
              placeholder="Describe the food"
              value={formData.description}
              onChange={handleChange}
            />

            <label>Quantity</label>
            <input
              type="number"
              name="quantity"
              placeholder="Enter quantity"
              value={formData.quantity}
              onChange={handleChange}
              min="1"
              step="1"
              required
            />

            <label>Unit</label>
            <select
              name="unit"
              value={formData.unit}
              onChange={handleChange}
              required
            >
              <option value="">Select unit</option>
              <option value="kg">Kilograms</option>
              <option value="litres">Litres</option>
              <option value="packets">Packets</option>
              <option value="plates">Plates</option>
            </select>

            <label>Food Category</label>
            <select
              name="food_category"
              value={formData.food_category}
              onChange={handleChange}
              required
            >
              <option value="">Select category</option>
              <option value="vegetarian">Vegetarian</option>
              <option value="non-vegetarian">Non-Vegetarian</option>
              <option value="vegan">Vegan</option>
            </select>

            <label>Expiry Date and Time</label>
            <input
              type="datetime-local"
              name="expiry_date"
              value={formData.expiry_date}
              onChange={handleChange}
              required
            />

            <h3>Pickup Location Details</h3>

            <label>House / Building / Shop Name</label>
            <input
              type="text"
              name="house_building"
              placeholder="e.g. ABC Restaurant"
              value={formData.house_building}
              onChange={handleChange}
            />

            <label>Street / Road</label>
<input
  type="text"
  name="street"
  placeholder="e.g. Main Road, Road No. 3"
  value={formData.street}
  onChange={handleChange}
  minLength={3}
  required
/>

<label>Locality / Area</label>
<input
  type="text"
  name="locality"
  placeholder="e.g. Almasguda"
  value={formData.locality}
  onChange={handleChange}
  minLength={3}
  required
/>

            <label>City</label>
            <input
              type="text"
              name="city"
              placeholder="e.g. Hyderabad"
              value={formData.city}
              onChange={handleChange}
              required
            />

            <label>State</label>
            <input
              type="text"
              name="state"
              placeholder="e.g. Telangana"
              value={formData.state}
              onChange={handleChange}
              required
            />

            <label>PIN Code</label>
            <input
              type="text"
              name="pincode"
              placeholder="Enter 6-digit PIN code"
              value={formData.pincode}
              onChange={handleChange}
              maxLength={6}
              pattern="[0-9]{6}"
              title="Enter a valid 6-digit PIN code"
              required
            />

            <button type="submit" disabled={loading}>
  {loading
    ? isEditing
      ? "Updating..."
      : "Creating..."
    : isEditing
      ? "Update Donation"
      : "Create Donation"}
</button>
            <button
  type="button"
  onClick={() => {
    setShowDonationForm(false);
    setIsEditing(false);
    setEditingDonationId(null);
    setFormData(initialFormData);
    setMessage("");
    setError("");
  }}
>
  Cancel
</button>

          </form>
        </div>
      )}

    </div>
  );
}

export default DonorDashboard;
