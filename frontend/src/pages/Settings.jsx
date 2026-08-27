import { useState } from "react";
import api from "../api";
import { useAuth } from "../contexts/AuthContext";
import ErrorMessage from "../components/ErrorMessage";

export default function Settings() {
  const { user, refresh } = useAuth();

  const [name, setName] = useState(user?.name || "");
  const [profileMsg, setProfileMsg] = useState("");
  const [profileErr, setProfileErr] = useState("");
  const [saving, setSaving] = useState(false);

  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteResult, setInviteResult] = useState(null);
  const [inviteErr, setInviteErr] = useState("");
  const [inviting, setInviting] = useState(false);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setProfileMsg("");
    setProfileErr("");
    try {
      await api.put("/settings/profile", { name });
      await refresh();
      setProfileMsg("Profile updated.");
    } catch (err) {
      setProfileErr(err.response?.data?.detail || "Failed to update profile.");
    } finally {
      setSaving(false);
    }
  };

  const handleInvite = async (e) => {
    e.preventDefault();
    setInviting(true);
    setInviteResult(null);
    setInviteErr("");
    try {
      const res = await api.post("/teams/invite", { email: inviteEmail });
      setInviteResult(res.data);
      setInviteEmail("");
    } catch (err) {
      setInviteErr(err.response?.data?.detail || "Failed to generate invite.");
    } finally {
      setInviting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Settings</h1>
        <p>Manage your profile and team</p>
      </div>

      <div className="card">
        <div className="card-header">Profile</div>
        <form onSubmit={handleProfileSave}>
          <div className="form-group">
            <label className="form-label" htmlFor="email-display">Email</label>
            <input
              id="email-display"
              className="form-input"
              type="email"
              value={user?.email || ""}
              disabled
              style={{ background: "var(--color-slate-50)", color: "var(--color-slate-400)" }}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="name">Full name</label>
            <input
              id="name"
              className="form-input"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>
          <ErrorMessage message={profileErr} />
          {profileMsg && (
            <p style={{ color: "var(--color-success)", fontSize: "var(--font-size-sm)", marginBottom: "var(--space-3)" }}>
              {profileMsg}
            </p>
          )}
          <button className="btn btn-primary" type="submit" disabled={saving}>
            {saving ? "Saving…" : "Save changes"}
          </button>
        </form>
      </div>

      <div className="card">
        <div className="card-header">Invite a team member</div>
        <form onSubmit={handleInvite}>
          <div className="form-group">
            <label className="form-label" htmlFor="invite-email">Email address</label>
            <input
              id="invite-email"
              className="form-input"
              type="email"
              value={inviteEmail}
              onChange={(e) => setInviteEmail(e.target.value)}
              placeholder="colleague@example.com"
              required
            />
          </div>
          <ErrorMessage message={inviteErr} />
          <button className="btn btn-secondary" type="submit" disabled={inviting}>
            {inviting ? "Generating…" : "Generate invite code"}
          </button>
        </form>
        {inviteResult && (
          <div style={{ marginTop: "var(--space-4)" }}>
            <p style={{ fontSize: "var(--font-size-sm)", color: "var(--color-slate-500)", marginBottom: "var(--space-1)" }}>
              {inviteResult.message}
            </p>
            <span className="invite-code-display">{inviteResult.invite_code}</span>
          </div>
        )}
      </div>
    </div>
  );
}
