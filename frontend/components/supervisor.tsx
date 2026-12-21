"use client";

import { FormEvent, useEffect, useState } from "react";
import {
  Account,
  Cycle,
  Profile,
  cyclePath,
  errorMessage,
  formatTime,
  optional,
  parseList,
  request,
} from "@/services/api";
import { Badge, Busy, Notice, PageHeading, Panel } from "./ui";
import Results from "./results";

export default function SupervisorWorkspace({
  token,
  cycle,
  account,
  tab,
}: {
  token: string;
  cycle: Cycle;
  account: Account;
  tab: string;
}) {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [areas, setAreas] = useState("");
  const [publications, setPublications] = useState("");
  const [capacity, setCapacity] = useState("0");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const stored = await optional(
        request<Profile>(cyclePath(cycle, "/supervisor-profile/me"), token),
        "profile_not_found",
      );
      setProfile(stored);
      setAreas(stored?.research_areas.join(", ") ?? "");
      setPublications(stored?.publications_text ?? "");
      setCapacity(String(stored?.proposed_capacity ?? 0));
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [cycle.id, token]);

  async function save(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      const result = await request<Profile>(
        cyclePath(cycle, "/supervisor-profile/me"),
        token,
        "PUT",
        {
          research_areas: parseList(areas),
          publications_text: publications,
          proposed_capacity: Number(capacity),
        },
      );
      setProfile(result);
      setSuccess("Research profile and proposed capacity saved.");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  if (tab === "result")
    return <Results token={token} cycle={cycle} account={account} />;

  return (
    <>
      <PageHeading
        title="Research profile"
        description="Keep your research interests and supervision capacity up to date for the allocation cycle."
        meta={
          <>
            <span>
              Deadline: {formatTime(cycle.preference_deadline, cycle.time_zone)}{" "}
              ({cycle.time_zone})
            </span>
            <button
              type="button"
              className="button secondary compact"
              onClick={load}
              disabled={loading || busy}
            >
              Refresh
            </button>
          </>
        }
      />
      <Notice message={error} />
      <Notice message={success} tone="success" />
      {cycle.inputs_frozen && (
        <Notice
          message="The cycle is frozen. Your saved profile is read-only."
          tone="info"
        />
      )}
      {loading ? (
        <Busy />
      ) : (
        <div className="two-columns proposal-columns">
          <Panel
            title="Research and publications"
            subtitle="These details are used to calculate topic similarity."
          >
            <form className="form-stack" onSubmit={save}>
              <label className="field">
                <span>Research areas</span>
                <input
                  value={areas}
                  onChange={(event) => setAreas(event.target.value)}
                  disabled={cycle.inputs_frozen || busy}
                  required
                  placeholder="Software engineering, cloud computing, DevOps"
                />
                <small>Separate research areas with commas.</small>
              </label>
              <label className="field">
                <span>Publications and research interests</span>
                <textarea
                  value={publications}
                  onChange={(event) => setPublications(event.target.value)}
                  disabled={cycle.inputs_frozen || busy}
                  rows={8}
                  placeholder="Recent research projects, publication titles and abstracts…"
                />
              </label>
              <label className="field">
                <span>Proposed student capacity</span>
                <input
                  type="number"
                  min="0"
                  max="2147483647"
                  step="1"
                  value={capacity}
                  onChange={(event) => setCapacity(event.target.value)}
                  disabled={cycle.inputs_frozen || busy}
                  required
                />
              </label>
              <div className="form-actions-row">
                <button
                  className="button primary"
                  type="submit"
                  disabled={cycle.inputs_frozen || busy}
                >
                  Save profile
                </button>
              </div>
            </form>
          </Panel>

          <Panel
            title="Supervision capacity"
            subtitle="The coordinator confirms the capacity for this cycle."
            action={
              <Badge
                tone={profile?.approved_capacity != null ? "green" : "amber"}
              >
                {profile?.approved_capacity != null
                  ? "Approved"
                  : "Awaiting approval"}
              </Badge>
            }
          >
            <div className="capacity-overview">
              <div>
                <small>Proposed places</small>
                <strong>{profile?.proposed_capacity ?? "—"}</strong>
              </div>
              <div>
                <small>Approved places</small>
                <strong>{profile?.approved_capacity ?? "—"}</strong>
              </div>
            </div>
            <p className="muted text-sm m-0">
              Only approved capacity is used by the matching algorithm.
            </p>
          </Panel>
        </div>
      )}
    </>
  );
}
