import { useState, useEffect, useCallback } from "react";
import api from "../api";
import { useAuth } from "../contexts/AuthContext";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";

export default function Dashboard() {
  const { user } = useAuth();
  const [moodData, setMoodData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [checkinMood, setCheckinMood] = useState(null);
  const [checkinNote, setCheckinNote] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [checkinError, setCheckinError] = useState("");
  const [alreadyCheckedIn, setAlreadyCheckedIn] = useState(false);

  const fetchMood = useCallback(async () => {
    try {
      const res = await api.get("/dashboard/mood");
      setMoodData(res.data);
    } catch (err) {
      setError("Could not load dashboard data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMood();
  }, [fetchMood]);

  const handleCheckin = async (e) => {
    e.preventDefault();
    if (!checkinMood) return;
    setSubmitting(true);
    setCheckinError("");
    try {
      await api.post("/checkins", { mood: checkinMood, note: checkinNote || null });
      setAlreadyCheckedIn(true);
      setCheckinMood(null);
      setCheckinNote("");
      fetchMood();
    } catch (err) {
      if (err.response?.status === 409) {
        setAlreadyCheckedIn(true);
      } else {
        setCheckinError(err.response?.data?.detail || "Check-in failed.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Today's team mood at a glance</p>
      </div>

      <ErrorMessage message={error} />

      {!alreadyCheckedIn && (
        <form className="checkin-form" onSubmit={handleCheckin}>
          <div className="checkin-form-header">How are you feeling today, {user?.name?.split(" ")[0]}?</div>
          <div className="mood-selector">
            {[1, 2, 3, 4, 5].map((m) => (
              <button
                key={m}
                type="button"
                className={`mood-btn${checkinMood === m ? " selected" : ""}`}
                onClick={() => setCheckinMood(m)}
              >
                {m}
              </button>
            ))}
          </div>
          <div className="form-group">
            <input
              className="form-input"
              type="text"
              placeholder="Add a quick note (optional)"
              value={checkinNote}
              onChange={(e) => setCheckinNote(e.target.value)}
              maxLength={500}
            />
          </div>
          <ErrorMessage message={checkinError} />
          <button className="btn btn-primary" type="submit" disabled={!checkinMood || submitting}>
            {submitting ? "Checking in…" : "Check in"}
          </button>
        </form>
      )}

      {alreadyCheckedIn && (
        <div className="card" style={{ marginBottom: "var(--space-6)" }}>
          <p style={{ color: "var(--color-accent-hex)", fontWeight: 600 }}>
            ✓ You've checked in for today. Come back tomorrow!
          </p>
        </div>
      )}

      <div className="metric-row">
        <div className="metric-card">
          <div className="metric-label">Average Mood</div>
          <div className="metric-value accent">
            {moodData?.average_mood > 0 ? moodData.average_mood.toFixed(1) : "—"}
          </div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Check-ins Today</div>
          <div className="metric-value">{moodData?.checkin_count ?? 0}</div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">Today's entries</div>
        {moodData?.entries?.length > 0 ? (
          <div className="checkin-list">
            {moodData.entries.map((entry, i) => (
              <div className="checkin-item" key={i}>
                <span className="checkin-user">{entry.user_name}</span>
                <span className="checkin-note">{entry.note || "—"}</span>
                <span className={`mood-badge mood-${entry.mood}`}>{entry.mood}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>No check-ins yet today. Be the first!</p>
          </div>
        )}
      </div>
    </div>
  );
}
