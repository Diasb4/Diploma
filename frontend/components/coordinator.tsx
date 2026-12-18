"use client";

import { FormEvent, useEffect, useState } from "react";
import {
  Account,
  Assignment,
  AuditEvent,
  Capacity,
  Cycle,
  ItemList,
  Paged,
  Policy,
  QuotaUsage,
  Readiness,
  Run,
  closed,
  cyclePath,
  errorMessage,
  formatTime,
  optional,
  pretty,
  request,
} from "@/services/api";
import {
  Badge,
  Busy,
  Empty,
  ModalDialog,
  Notice,
  PageHeading,
  Panel,
} from "./ui";

function capitalize(value: string) {
  return value ? value[0].toUpperCase() + value.slice(1) : value;
}

export function CreateCycle({
  token,
  onCreated,
}: {
  token: string;
  onCreated: (cycle: Cycle) => void;
}) {
  const [name, setName] = useState("Thesis allocation 2026–27");
  const [deadline, setDeadline] = useState("");
  const [timeZone, setTimeZone] = useState("Asia/Almaty");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function create(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const result = await request<Cycle>("/cycles", token, "POST", {
        name,
        preference_deadline: new Date(deadline).toISOString(),
        time_zone: timeZone,
      });
      onCreated(result);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="max-w-3xl">
      <Panel
        title="Create an allocation cycle"
        subtitle="Set the cycle name and preference submission deadline."
      >
        <Notice message={error} />
        <form className="form-stack" onSubmit={create}>
          <label className="field">
            <span>Cycle name</span>
            <input
              value={name}
              onChange={(event) => setName(event.target.value)}
              required
            />
          </label>
          <label className="field">
            <span>Preference deadline (local time)</span>
            <input
              type="datetime-local"
              value={deadline}
              onChange={(event) => setDeadline(event.target.value)}
              required
            />
          </label>
          <label className="field">
            <span>Display time zone</span>
            <input
              value={timeZone}
              onChange={(event) => setTimeZone(event.target.value)}
              required
            />
            <small>IANA time zone, e.g. Asia/Almaty.</small>
          </label>
          <div className="form-actions">
            <button className="button primary" type="submit" disabled={busy}>
              Create cycle
            </button>
          </div>
        </form>
      </Panel>
    </div>
  );
}

function CapacityRow({
  row,
  disabled,
  onApprove,
}: {
  row: Capacity;
  disabled: boolean;
  onApprove: (id: string, value: number) => void;
}) {
  const [value, setValue] = useState(
    String(row.approved_capacity ?? row.proposed_capacity ?? 0),
  );
  useEffect(() => {
    setValue(String(row.approved_capacity ?? row.proposed_capacity ?? 0));
  }, [row.approved_capacity, row.proposed_capacity]);
  return (
    <tr>
      <td>
        <strong>{row.name}</strong>
      </td>
      <td>{row.proposed_capacity ?? "Not submitted"}</td>
      <td>
        {row.approved_capacity === null ? (
          <Badge tone="amber">Pending</Badge>
        ) : (
          <Badge tone="green">{row.approved_capacity} approved</Badge>
        )}
      </td>
      <td>
        <form
          className="inline-form"
          onSubmit={(event) => {
            event.preventDefault();
            onApprove(row.supervisor_id, Number(value));
          }}
        >
          <input
            aria-label={`Capacity for ${row.name}`}
            type="number"
            min="0"
            max="2147483647"
            step="1"
            required
            value={value}
            onChange={(event) => setValue(event.target.value)}
            disabled={disabled || row.proposed_capacity === null}
          />
          <button
            type="submit"
            className="button secondary compact"
            disabled={disabled || row.proposed_capacity === null}
          >
            Approve
          </button>
        </form>
      </td>
    </tr>
  );
}

export default function CoordinatorWorkspace({
  token,
  cycle,
  tab,
  navigate,
  refreshCycle,
  onCreated,
}: {
  token: string;
  cycle: Cycle;
  tab: string;
  navigate: (tab: string) => void;
  refreshCycle: () => Promise<void>;
  onCreated: (cycle: Cycle) => void;
}) {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [enrolled, setEnrolled] = useState<Account[]>([]);
  const [capacities, setCapacities] = useState<Capacity[]>([]);
  const [readiness, setReadiness] = useState<Readiness | null>(null);
  const [policy, setPolicy] = useState<Policy | null>(null);
  const [topicWeight, setTopicWeight] = useState("0.60");
  const [preferenceWeight, setPreferenceWeight] = useState("0.40");
  const [run, setRun] = useState<Run | null>(null);
  const [assignments, setAssignments] = useState<Paged<Assignment> | null>(
    null,
  );
  const [quotas, setQuotas] = useState<QuotaUsage[]>([]);
  const [ineligible, setIneligible] = useState<
    { student_id: string; reason: string }[]
  >([]);
  const [showIneligible, setShowIneligible] = useState(false);
  const [audit, setAudit] = useState<Paged<AuditEvent> | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [createNew, setCreateNew] = useState(false);

  const path = (value: string) => cyclePath(cycle, value);
  const names = new Map(accounts.map((account) => [account.id, account.name]));
  const participantName = (id: string | null) =>
    id ? (names.get(id) ?? id) : "None";
  const enrolledIds = new Set(enrolled.map((account) => account.id));
  const pending = accounts.filter((account) => !enrolledIds.has(account.id));
  const canFreeze =
    readiness?.capacities.ok &&
    readiness.ranking_policy.ok &&
    !cycle.inputs_frozen;

  async function loadAssignments(currentRun: Run, page = 1) {
    const base = `/runs/${currentRun.run_id}`;
    setAssignments(
      await request<Paged<Assignment>>(
        path(`${base}/assignments?page=${page}&page_size=20`),
        token,
      ),
    );
  }

  async function loadAudit(page = 1) {
    setAudit(
      await request<Paged<AuditEvent>>(
        path(`/audit-events?page=${page}&page_size=20`),
        token,
      ),
    );
  }

  async function load() {
    const [people, members, caps, ready, currentPolicy, currentRun, excluded] =
      await Promise.all([
        request<ItemList<Account>>("/accounts", token),
        request<ItemList<Account>>(path("/enrollments"), token),
        request<ItemList<Capacity>>(path("/supervisor-capacities"), token),
        request<Readiness>(path("/readiness"), token),
        optional(
          request<Policy>(path("/ranking-policy"), token),
          "policy_not_found",
        ),
        optional(request<Run>(path("/runs/current"), token), "run_not_found"),
        request<ItemList<{ student_id: string; reason: string }>>(
          path("/ineligible-students"),
          token,
        ),
      ]);
    setAccounts(people.items);
    setEnrolled(members.items);
    setCapacities(caps.items);
    setReadiness(ready);
    setPolicy(currentPolicy);
    setRun(currentRun);
    setIneligible(excluded.items);
    if (currentPolicy) {
      setTopicWeight(currentPolicy.topic_weight.toFixed(2));
      setPreferenceWeight(currentPolicy.preference_weight.toFixed(2));
    }
    if (currentRun?.summary) {
      await Promise.all([
        loadAssignments(currentRun),
        request<ItemList<QuotaUsage>>(
          path(`/runs/${currentRun.run_id}/quota-usage`),
          token,
        ).then((value) => setQuotas(value.items)),
      ]);
    } else {
      setAssignments(null);
      setQuotas([]);
    }
    await loadAudit();
  }

  async function reload() {
    setLoading(true);
    setError(null);
    try {
      await load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void reload();
  }, [cycle.id, token]);

  async function act(
    action: () => Promise<unknown>,
    message: string,
    cycleChanged = false,
  ) {
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      await action();
      if (cycleChanged) await refreshCycle();
      await load();
      setSuccess(message);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function download() {
    try {
      const response = await fetch(`/api/v1${path("/export.csv")}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok)
        throw new Error("Could not export the published allocation.");
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement("a");
      link.href = url;
      link.download = "allocation.csv";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function pageChange(page: number, isAudit = false) {
    setError(null);
    try {
      if (isAudit) await loadAudit(page);
      else if (run) await loadAssignments(run, page);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  const refreshBtn = (
    <button
      type="button"
      className="button secondary compact"
      onClick={reload}
      disabled={loading || busy}
    >
      Refresh
    </button>
  );

  const alerts = (
    <>
      <Notice message={error} />
      <Notice message={success} tone="success" />
    </>
  );

  if (loading) return <Busy />;

  if (tab === "audit") {
    return (
      <>
        <PageHeading
          title="Audit log"
          description="Trace actions, actors, and versions recorded throughout the allocation cycle."
          meta={refreshBtn}
        />
        {alerts}
        <Panel
          title="Cycle events"
          action={<Badge>{audit?.total ?? 0} events</Badge>}
        >
          {!audit?.items.length ? (
            <Empty title="No audit events yet" />
          ) : (
            <>
              <div
                className="table-wrap"
                tabIndex={0}
                role="region"
                aria-label="Audit events"
              >
                <table>
                  <thead>
                    <tr>
                      <th>Time</th>
                      <th>Actor</th>
                      <th>Action</th>
                      <th>Entity</th>
                      <th>Version</th>
                    </tr>
                  </thead>
                  <tbody>
                    {audit.items.map((event) => (
                      <tr key={event.id}>
                        <td>
                          {formatTime(event.occurred_at, cycle.time_zone)}
                        </td>
                        <td>{participantName(event.actor_id)}</td>
                        <td>{pretty(event.action)}</td>
                        <td>
                          <span>{pretty(event.entity_type)}</span>
                          <small title={event.entity_id}>
                            {event.entity_id.slice(0, 12)}
                          </small>
                        </td>
                        <td>{event.version ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <Pagination
                page={audit.page}
                size={audit.page_size}
                total={audit.total}
                shown={audit.items.length}
                noun="events"
                change={(page) => pageChange(page, true)}
              />
            </>
          )}
        </Panel>
      </>
    );
  }

  if (tab === "setup") {
    return (
      <>
        <PageHeading
          title="Cycle setup"
          description="Enroll participants and confirm supervisor quotas before freezing the input snapshot."
          meta={
            <>
              <span>
                Deadline:{" "}
                {formatTime(cycle.preference_deadline, cycle.time_zone)} (
                {cycle.time_zone})
              </span>
              {refreshBtn}
            </>
          }
        />
        {alerts}
        {cycle.status === "published" && (
          <div className="mb-4">
            <button
              type="button"
              className="button secondary"
              onClick={() => setCreateNew((value) => !value)}
            >
              New cycle
            </button>
            {createNew && (
              <div className="mt-3">
                <CreateCycle token={token} onCreated={onCreated} />
              </div>
            )}
          </div>
        )}
        <div className="stats-grid three">
          <Stat
            label="Enrolled students"
            value={enrolled.filter((row) => row.role === "student").length}
          />
          <Stat
            label="Enrolled supervisors"
            value={enrolled.filter((row) => row.role === "supervisor").length}
          />
          <Stat
            label="Approved capacity"
            value={capacities.reduce(
              (sum, row) => sum + (row.approved_capacity ?? 0),
              0,
            )}
          />
        </div>
        <div className="two-columns mb-5">
          <Panel
            title="Available accounts"
            subtitle="Select participants to enroll in this cycle."
          >
            {!pending.length ? (
              <Empty title="All accounts are enrolled" />
            ) : (
              <div className="supervisor-list">
                {pending.map((person) => (
                  <div className="supervisor-row" key={person.id}>
                    <div className="grow min-w-0">
                      <strong>{person.name}</strong>
                      <small>{capitalize(pretty(person.role))}</small>
                    </div>
                    <button
                      type="button"
                      className="button tinted compact"
                      disabled={busy || closed(cycle)}
                      onClick={() =>
                        act(
                          () =>
                            request(path("/enrollments"), token, "POST", {
                              account_id: person.id,
                            }),
                          `${person.name} enrolled.`,
                        )
                      }
                    >
                      Enroll
                    </button>
                  </div>
                ))}
              </div>
            )}
          </Panel>
          <Panel
            title="Enrolled participants"
            action={<Badge>{enrolled.length} enrolled</Badge>}
          >
            {!enrolled.length ? (
              <Empty title="No participants enrolled" />
            ) : (
              <div className="supervisor-list">
                {enrolled.map((person) => (
                  <div className="supervisor-row" key={person.id}>
                    <div className="grow min-w-0">
                      <strong>{person.name}</strong>
                      <small>{capitalize(pretty(person.role))}</small>
                    </div>
                    <Badge tone="green">Enrolled</Badge>
                  </div>
                ))}
              </div>
            )}
          </Panel>
        </div>
        <Panel
          title="Supervisor capacity approvals"
          subtitle="Proposed capacities require coordinator approval."
          action={
            <Badge tone={readiness?.capacities.ok ? "green" : "amber"}>
              {readiness?.capacities.approved ?? 0} of{" "}
              {readiness?.capacities.total ?? 0} approved
            </Badge>
          }
        >
          {!capacities.length ? (
            <Empty title="No enrolled supervisors" />
          ) : (
            <div
              className="table-wrap"
              tabIndex={0}
              role="region"
              aria-label="Supervisor capacities"
            >
              <table>
                <thead>
                  <tr>
                    <th>Supervisor</th>
                    <th>Proposed</th>
                    <th>Approved</th>
                    <th>Set capacity</th>
                  </tr>
                </thead>
                <tbody>
                  {capacities.map((row) => (
                    <CapacityRow
                      key={row.supervisor_id}
                      row={row}
                      disabled={cycle.inputs_frozen || busy}
                      onApprove={(id, value) =>
                        act(
                          () =>
                            request(
                              path(`/supervisors/${id}/capacity`),
                              token,
                              "PUT",
                              { capacity: value },
                            ),
                          "Capacity approved.",
                        )
                      }
                    />
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <div className="panel-footer">
            <small>
              Manage ranking weights and allocation on the Allocation tab.
            </small>
            <button
              type="button"
              className="button primary"
              onClick={() => navigate("allocation")}
            >
              Go to Allocation
            </button>
          </div>
        </Panel>
      </>
    );
  }

  const weightSum = Number(topicWeight) + Number(preferenceWeight);
  const weightsValid =
    !Number.isNaN(weightSum) &&
    Number(topicWeight) >= 0 &&
    Number(preferenceWeight) >= 0 &&
    Math.abs(weightSum - 1) <= 0.000001;

  const checksPass =
    !!run?.validations &&
    run.validations.length === 4 &&
    run.validations.every((check) => check.passed);

  const runShortId = run ? run.run_id.slice(0, 8) : null;

  return (
    <>
      <PageHeading
        title="Allocation"
        description="Run the matching on the frozen input, check the draft, then publish."
        meta={
          <>
            <span>
              {cycle.inputs_frozen_at
                ? `Inputs frozen: ${formatTime(cycle.inputs_frozen_at, cycle.time_zone)} (${cycle.time_zone})`
                : `Cycle: ${cycle.name} (${capitalize(pretty(cycle.status))})`}
            </span>
            {refreshBtn}
          </>
        }
      />
      {alerts}

      <div className="allocation-grid">
        <div className="stack">
          <Panel title="Before you run" subtitle="All three checks must pass.">
            <div className="readiness-list">
              <ReadinessRow
                done={!!readiness?.capacities.ok}
                title="Capacities approved"
                detail={`${readiness?.capacities.approved ?? 0} of ${readiness?.capacities.total ?? 0} supervisors`}
              />
              <ReadinessRow
                done={!!readiness?.ranking_policy.ok}
                title="Ranking policy approved"
                detail={
                  readiness?.ranking_policy.version
                    ? `Version ${readiness.ranking_policy.version}`
                    : "Approval required"
                }
              />
              <ReadinessRow
                done={!!readiness?.snapshot.ok}
                title="Input snapshot frozen"
                detail={
                  readiness?.snapshot.ok
                    ? `${readiness.snapshot.eligible_students ?? 0} eligible students, ${readiness.snapshot.ineligible_students ?? ineligible.length} ineligible`
                    : "Freeze required"
                }
              />
            </div>

            <div className="mt-3">
              <button
                type="button"
                className="link-button"
                onClick={() => setShowIneligible(true)}
              >
                Show ineligible students and reasons ({ineligible.length})
              </button>
            </div>

            <div className="mt-4 flex flex-col gap-2">
              {!cycle.inputs_frozen ? (
                <button
                  type="button"
                  className="button secondary w-full"
                  disabled={busy || !canFreeze}
                  onClick={() =>
                    act(
                      () => request(path("/snapshots"), token, "POST"),
                      "Inputs frozen.",
                      true,
                    )
                  }
                >
                  Freeze inputs
                </button>
              ) : (
                cycle.status === "frozen" && (
                  <button
                    type="button"
                    className="button secondary w-full"
                    disabled={busy}
                    onClick={() =>
                      act(
                        () => request(path("/reopen"), token, "POST"),
                        "Inputs reopened. Earlier snapshots remain in the audit history.",
                        true,
                      )
                    }
                  >
                    Reopen inputs
                  </button>
                )
              )}

              <button
                type="button"
                className="button primary w-full"
                disabled={
                  busy ||
                  !readiness?.can_run ||
                  run?.status === "published" ||
                  run?.status === "draft"
                }
                onClick={() =>
                  act(
                    () => request(path("/runs"), token, "POST"),
                    "Allocation completed.",
                  )
                }
              >
                Run allocation
              </button>
              <small>Disabled until all three checks pass.</small>
            </div>
          </Panel>

          <Panel
            title="Ranking policy"
            subtitle="Weights are 0 or more and add up to 1."
            action={
              <Badge tone={policy ? "neutral" : "amber"}>
                {policy ? `Active version ${policy.version}` : "Not set"}
              </Badge>
            }
          >
            <form
              className="form-stack"
              onSubmit={(event) => {
                event.preventDefault();
                void act(
                  () =>
                    request(path("/ranking-policy"), token, "POST", {
                      topic_weight: Number(topicWeight),
                      preference_weight: Number(preferenceWeight),
                      gpa_weight: 0,
                      gpa_enabled: false,
                    }),
                  "Ranking policy approved.",
                );
              }}
            >
              <div className="field">
                <label htmlFor="topic-weight">
                  Topic fit weight (semantic match)
                </label>
                <div className="policy-row-split">
                  <input
                    id="topic-weight"
                    type="number"
                    min="0"
                    max="1"
                    step="0.01"
                    required
                    value={topicWeight}
                    onChange={(event) => setTopicWeight(event.target.value)}
                    disabled={cycle.inputs_frozen || busy}
                  />
                  <div className="policy-sum-box">
                    <strong>Sum: {weightSum.toFixed(2)}</strong>
                    <span className="muted">
                      {weightsValid ? "Valid" : "Must equal 1.00"}
                    </span>
                  </div>
                </div>
              </div>

              <div className="field">
                <label htmlFor="pref-weight">Preference rank weight</label>
                <div className="policy-row-split">
                  <input
                    id="pref-weight"
                    type="number"
                    min="0"
                    max="1"
                    step="0.01"
                    required
                    value={preferenceWeight}
                    onChange={(event) =>
                      setPreferenceWeight(event.target.value)
                    }
                    disabled={cycle.inputs_frozen || busy}
                  />
                </div>
              </div>

              <div className="field">
                <label htmlFor="gpa-weight">GPA weight (optional)</label>
                <div className="policy-row-split">
                  <input
                    id="gpa-weight"
                    type="number"
                    value="0.00"
                    disabled
                    readOnly
                  />
                  <label className="policy-gpa-check">
                    <input type="checkbox" checked={false} disabled readOnly />
                    <span>Use approved GPA</span>
                  </label>
                </div>
              </div>

              <button
                className="button secondary w-full"
                type="submit"
                disabled={cycle.inputs_frozen || busy || !weightsValid}
              >
                Save as new version
              </button>
            </form>

            <p className="model-note">
              A run keeps the policy version it started with.
              <br />
              Ties: list acceptance time, then student ID.
            </p>
          </Panel>
        </div>

        <Panel
          title={
            run
              ? run.status === "published"
                ? `Published allocation, run ${runShortId}`
                : `Draft allocation, run ${runShortId}`
              : "Draft allocation"
          }
          subtitle={
            run?.status === "published" && run.published_at
              ? `Published ${formatTime(run.published_at, cycle.time_zone)} · version ${run.published_version}`
              : "Students and supervisors cannot see the draft until you publish it."
          }
          action={
            <Badge
              tone={
                run?.status === "published"
                  ? "green"
                  : run?.status === "failed"
                    ? "red"
                    : "neutral"
              }
            >
              Status:{" "}
              {run?.status === "published"
                ? "Published"
                : run?.status === "draft"
                  ? "Draft, not published"
                  : run?.status === "failed"
                    ? "Failed"
                    : "Not started"}
            </Badge>
          }
        >
          {!run ? (
            <Empty title="No allocation run yet">
              Approve capacities and ranking policy, freeze the snapshot, then
              click Run allocation.
            </Empty>
          ) : run.status === "failed" ? (
            <Notice message={run.failure_reason ?? "Allocation failed."} />
          ) : (
            run.summary && (
              <>
                <div className="stats-grid">
                  <Stat
                    label="Assigned"
                    value={`${run.summary.assigned} of ${run.summary.eligible_students}`}
                  />
                  <Stat label="Unmatched" value={run.summary.unmatched} />
                  <Stat
                    label="First-choice satisfaction"
                    value={
                      run.summary.first_choice_satisfaction.value === null
                        ? "N/A"
                        : run.summary.first_choice_satisfaction.value.toFixed(2)
                    }
                  />
                  <Stat
                    label="Quota used"
                    value={`${run.summary.quota_used.used} of ${run.summary.quota_used.capacity}`}
                  />
                </div>

                <div className="checks-strip">
                  <span className="checks-label">Checks</span>
                  {run.validations?.map((check) => (
                    <span
                      key={check.check}
                      className={
                        check.passed ? "validation passed" : "validation failed"
                      }
                    >
                      {capitalize(pretty(check.check))}:{" "}
                      {check.passed ? "OK" : "Failed"}
                    </span>
                  ))}
                </div>

                {assignments && (
                  <>
                    {!assignments.items.length ? (
                      <Empty title="No eligible students" />
                    ) : (
                      <>
                        <div
                          className="table-wrap"
                          tabIndex={0}
                          role="region"
                          aria-label="Student assignments"
                        >
                          <table>
                            <thead>
                              <tr>
                                <th>Student</th>
                                <th>Supervisor</th>
                                <th>Rank in student&apos;s list</th>
                                <th>Outcome</th>
                              </tr>
                            </thead>
                            <tbody>
                              {assignments.items.map((row) => (
                                <tr key={row.student_id}>
                                  <td>{participantName(row.student_id)}</td>
                                  <td>{participantName(row.supervisor_id)}</td>
                                  <td>{row.preference_rank ?? "None"}</td>
                                  <td>
                                    {row.outcome === "assigned" ? (
                                      <span>Assigned</span>
                                    ) : (
                                      <span className="outcome-unmatched">
                                        {capitalize(pretty(row.outcome))}
                                        {row.reason
                                          ? `, ${pretty(row.reason)}`
                                          : ""}
                                      </span>
                                    )}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                        <Pagination
                          page={assignments.page}
                          size={assignments.page_size}
                          total={assignments.total}
                          shown={assignments.items.length}
                          noun="eligible students"
                          change={(page) => pageChange(page)}
                        />
                      </>
                    )}
                  </>
                )}

                {!!quotas.length && (
                  <div className="quota-section">
                    <div className="quota-section-header">
                      <h3>Quota usage by supervisor</h3>
                      <span>
                        Showing {quotas.length} of {quotas.length} supervisors
                      </span>
                    </div>
                    <div className="quota-list">
                      {quotas.map((row) => (
                        <div className="quota-row" key={row.supervisor_id}>
                          <span className="quota-name" title={row.name}>
                            {row.name}
                          </span>
                          <div className="quota-track" aria-hidden="true">
                            <div
                              style={{
                                width: `${row.capacity ? Math.min(100, (row.assigned / row.capacity) * 100) : 0}%`,
                              }}
                            />
                          </div>
                          <span className="quota-count">
                            {row.assigned} of {row.capacity}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <p className="model-note">
                  Algorithm: {run.algorithm_version} · Model:{" "}
                  {run.model_version}
                </p>

                <div className="draft-action-bar">
                  <div className="draft-action-left">
                    <button
                      type="button"
                      className="button primary"
                      disabled={busy || !checksPass || run.status !== "draft"}
                      onClick={() =>
                        act(
                          () =>
                            request(
                              path(`/runs/${run.run_id}/publish`),
                              token,
                              "POST",
                            ),
                          "Allocation published.",
                          true,
                        )
                      }
                    >
                      Publish allocation
                    </button>
                    <button
                      type="button"
                      className="button tinted"
                      disabled={run.status !== "published"}
                      onClick={download}
                    >
                      Export CSV
                    </button>
                    {run.status !== "published" && (
                      <small>Available after publication.</small>
                    )}
                  </div>

                  <button
                    type="button"
                    className="button secondary"
                    onClick={() => navigate("audit")}
                  >
                    View audit log
                  </button>
                </div>
              </>
            )
          )}
        </Panel>
      </div>

      <ModalDialog
        open={showIneligible}
        title="Ineligible students"
        onClose={() => setShowIneligible(false)}
        footer={
          <button
            type="button"
            className="button secondary"
            onClick={() => setShowIneligible(false)}
          >
            Close
          </button>
        }
      >
        {!ineligible.length ? (
          <p className="muted text-sm m-0">
            All enrolled students have eligible submissions.
          </p>
        ) : (
          <div className="simple-list">
            {ineligible.map((row) => (
              <div key={row.student_id}>
                <strong>{participantName(row.student_id)}</strong>
                <small>{capitalize(pretty(row.reason))}</small>
              </div>
            ))}
          </div>
        )}
      </ModalDialog>
    </>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="stat">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ReadinessRow({
  done,
  title,
  detail,
}: {
  done: boolean;
  title: string;
  detail: string;
}) {
  return (
    <div className="readiness-row">
      <div>
        <strong>{title}</strong>
        <small>{detail}</small>
      </div>
      <Badge tone={done ? "green" : "amber"}>{done ? "Ready" : "Pending"}</Badge>
    </div>
  );
}

function Pagination({
  page,
  size,
  total,
  shown,
  noun,
  change,
}: {
  page: number;
  size: number;
  total: number;
  shown: number;
  noun: string;
  change: (page: number) => void;
}) {
  return (
    <div className="table-footer">
      <span>
        Showing {shown} of {total} {noun}
      </span>
      <div className="pagination-controls">
        <button
          type="button"
          className="button secondary compact"
          disabled={page === 1}
          onClick={() => change(page - 1)}
        >
          Previous
        </button>
        <span className="page-number-box">{page}</span>
        <button
          type="button"
          className="button secondary compact"
          disabled={page * size >= total}
          onClick={() => change(page + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
}
