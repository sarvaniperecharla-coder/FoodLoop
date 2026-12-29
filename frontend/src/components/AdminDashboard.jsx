
import { useEffect, useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8001";

function AdminDashboard() {
  const [pendingNGOs, setPendingNGOs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [rejectionReasons, setRejectionReasons] = useState({});

  const fetchPendingNGOs = async () => {
    setLoading(true);
    setError("");

    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `${API_BASE_URL}/admin/ngos/pending`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error("Unable to fetch pending NGO applications.");
      }

      const data = await response.json();
      setPendingNGOs(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const loadPendingNGOs = async () => {
      try {
        const token = localStorage.getItem("access_token");

        const response = await fetch(
          `${API_BASE_URL}/admin/ngos/pending`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        if (!response.ok) {
          throw new Error("Unable to fetch pending NGO applications.");
        }

        const data = await response.json();
        setPendingNGOs(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadPendingNGOs();
  }, []);

  const approveNGO = async (ngoId) => {
    setMessage("");
    setError("");

    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `${API_BASE_URL}/admin/ngos/${ngoId}/approve`,
        {
          method: "PATCH",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to approve NGO.");
      }

      setPendingNGOs((previous) =>
        previous.filter((ngo) => ngo.id !== ngoId)
      );

      setMessage(`${data.organization_name} approved successfully.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const rejectNGO = async (ngoId) => {
    const reason = rejectionReasons[ngoId]?.trim();

    if (!reason) {
      setError("Please enter a rejection reason.");
      return;
    }

    setMessage("");
    setError("");

    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `${API_BASE_URL}/admin/ngos/${ngoId}/reject`,
        {
          method: "PATCH",
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            status: "rejected",
            rejection_reason: reason,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to reject NGO.");
      }

      setPendingNGOs((previous) =>
        previous.filter((ngo) => ngo.id !== ngoId)
      );

      setMessage(`${data.organization_name} rejected successfully.`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <main className="admin-dashboard">
      <h2>Admin Dashboard</h2>

      <p>Manage NGO applications and verification requests.</p>



      <section className="admin-section">
        <h3>Pending NGO Applications</h3>

        <button onClick={fetchPendingNGOs}>
          Refresh Applications
        </button>

        {loading && <p>Loading NGO applications...</p>}

        {error && <p className="error-message">{error}</p>}

        {message && <p className="success-message">{message}</p>}

        {!loading && pendingNGOs.length === 0 && (
          <p>No pending NGO applications.</p>
        )}

        {!loading &&
          pendingNGOs.map((ngo) => (
            <article className="admin-ngo-card" key={ngo.id}>
              <h3>{ngo.organization_name}</h3>

              <p>
                <strong>Registration Number:</strong>{" "}
                {ngo.registration_number || "Not provided"}
              </p>

              <p>
                <strong>Description:</strong>{" "}
                {ngo.description || "Not provided"}
              </p>

              <p>
                <strong>Address:</strong>{" "}
                {ngo.address}, {ngo.city}, {ngo.state} - {ngo.pincode}
              </p>

              <p>
                <strong>Service Radius:</strong>{" "}
                {ngo.service_radius_km} km
              </p>

              <p>
                <strong>Status:</strong>{" "}
                {ngo.verification_status}
              </p>

              <button
  className="approve-button"
  onClick={() => approveNGO(ngo.id)}
>
  Approve NGO
</button>
              <div>
                <label>
                  Rejection Reason:
                  <textarea
                   className="rejection-textarea"
                    value={rejectionReasons[ngo.id] || ""}
                    onChange={(event) =>
                      setRejectionReasons((previous) => ({
                        ...previous,
                        [ngo.id]: event.target.value,
                      }))
                    }
                    placeholder="Enter reason for rejection"
                  />
                </label>

                <button
  className="reject-button"
  onClick={() => rejectNGO(ngo.id)}
>
  Reject NGO
</button>
              </div>
            </article>
          ))}
      </section>
    </main>
  );
}

export default AdminDashboard;
