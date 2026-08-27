import { useState, useEffect } from "react";
import api from "../api";
import { useAuth } from "../contexts/AuthContext";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";

export default function Team() {
  const { user } = useAuth();
  const [team, setTeam] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user?.team_id) return;
    api
      .get(`/teams/${user.team_id}`)
      .then((res) => setTeam(res.data))
      .catch(() => setError("Could not load team data."))
      .finally(() => setLoading(false));
  }, [user?.team_id]);

  if (loading) return <LoadingSpinner />;

  return (
    <div>
      <div className="page-header">
        <h1>{team?.name || "Team"}</h1>
        <p>Team members and their latest check-ins</p>
      </div>

      <ErrorMessage message={error} />

      <div className="card">
        <div className="card-header">Members ({team?.members?.length ?? 0})</div>
        {team?.members?.length > 0 ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Latest mood</th>
                <th>Latest note</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {team.members.map((m) => (
                <tr key={m.id}>
                  <td style={{ fontWeight: "var(--font-weight-semibold)" }}>{m.name}</td>
                  <td>
                    {m.latest_mood ? (
                      <span className={`mood-badge mood-${m.latest_mood}`}>{m.latest_mood}</span>
                    ) : (
                      <span style={{ color: "var(--color-slate-400)", fontSize: "var(--font-size-xs)" }}>
                        No check-ins
                      </span>
                    )}
                  </td>
                  <td style={{ maxWidth: 200, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {m.latest_note || "—"}
                  </td>
                  <td style={{ color: "var(--color-slate-400)", fontVariantNumeric: "tabular-nums" }}>
                    {m.latest_checkin_date || "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="empty-state">
            <p>No team members to show.</p>
          </div>
        )}
      </div>
    </div>
  );
}
