import { useState, useEffect, useCallback } from "react";
import api from "../api";
import { useAuth } from "../contexts/AuthContext";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";

const LIMIT = 10;

export default function History() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = useCallback(
    async (p) => {
      if (!user?.team_id) return;
      setLoading(true);
      setError("");
      try {
        const res = await api.get(`/teams/${user.team_id}/checkins`, {
          params: { page: p, limit: LIMIT },
        });
        setData(res.data);
      } catch {
        setError("Could not load check-in history.");
      } finally {
        setLoading(false);
      }
    },
    [user?.team_id]
  );

  useEffect(() => {
    fetchHistory(page);
  }, [page, fetchHistory]);

  return (
    <div>
      <div className="page-header">
        <h1>History</h1>
        <p>All past check-ins across the team</p>
      </div>

      <ErrorMessage message={error} />

      {loading ? (
        <LoadingSpinner />
      ) : (
        <>
          <div className="card">
            {data?.items?.length > 0 ? (
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Member</th>
                    <th>Mood</th>
                    <th>Note</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((c) => (
                    <tr key={c.id}>
                      <td style={{ color: "var(--color-slate-400)", fontVariantNumeric: "tabular-nums", whiteSpace: "nowrap" }}>
                        {c.created_date}
                      </td>
                      <td style={{ fontWeight: "var(--font-weight-semibold)" }}>{c.user_name}</td>
                      <td>
                        <span className={`mood-badge mood-${c.mood}`}>{c.mood}</span>
                      </td>
                      <td style={{ maxWidth: 260, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                        {c.note || "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div className="empty-state">
                <h3>No check-ins yet</h3>
                <p>Team members haven't checked in yet.</p>
              </div>
            )}
          </div>

          {data && data.pages > 1 && (
            <div className="pagination">
              <button
                className="btn btn-secondary btn-sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                ← Prev
              </button>
              <span className="pagination-info">
                Page {data.page} of {data.pages}
              </span>
              <button
                className="btn btn-secondary btn-sm"
                disabled={page >= data.pages}
                onClick={() => setPage((p) => Math.min(data.pages, p + 1))}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
