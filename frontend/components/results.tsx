"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, GraduationCap } from "lucide-react";
import {
  Account,
  Assignment,
  Cycle,
  ItemList,
  cyclePath,
  errorMessage,
  optional,
  pretty,
  request,
} from "@/services/api";
import { Badge, Busy, Empty, Notice, PageHeading, Panel } from "./ui";

export default function Results({
  token,
  cycle,
  account,
}: {
  token: string;
  cycle: Cycle;
  account: Account;
}) {
  const [items, setItems] = useState<Assignment[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await optional(
        request<ItemList<Assignment>>(cyclePath(cycle, "/result/me"), token),
        "result_not_published",
      );
      setItems(result?.items ?? null);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [cycle.id, token]);

  return (
    <>
      <PageHeading
        title="Results"
        description={`Published allocation outcomes for ${cycle.name}.`}
        meta={
          <button
            type="button"
            className="button secondary compact"
            onClick={load}
            disabled={loading}
          >
            Refresh
          </button>
        }
      />
      <Notice message={error} />
      <Panel
        title={
          account.role === "student"
            ? "Your assignment"
            : "Your assigned students"
        }
        subtitle="Results become visible when the coordinator publishes the allocation."
      >
        {loading ? (
          <Busy />
        ) : items === null ? (
          <Empty title="Results are not published yet">
            Check back after the coordinator completes and publishes the
            allocation.
          </Empty>
        ) : account.role === "student" ? (
          items.length ? (
            <div className="result-card">
              <span className="result-icon" aria-hidden="true">
                {items[0].outcome === "assigned" ? (
                  <CheckCircle2 size={24} />
                ) : (
                  <GraduationCap size={24} />
                )}
              </span>
              <div>
                <Badge
                  tone={items[0].outcome === "assigned" ? "green" : "amber"}
                >
                  {items[0].outcome === "assigned"
                    ? "Assigned"
                    : items[0].outcome === "unmatched"
                      ? "Unmatched"
                      : "Ineligible"}
                </Badge>
                <h3>
                  {items[0].supervisor_name ??
                    (items[0].supervisor_id
                      ? items[0].supervisor_id
                      : "No supervisor assigned")}
                </h3>
                {items[0].preference_rank !== null && (
                  <p>Preference rank {items[0].preference_rank}</p>
                )}
                {items[0].reason && <p>{pretty(items[0].reason)}</p>}
              </div>
            </div>
          ) : (
            <Empty title="No outcome available" />
          )
        ) : items.length ? (
          <div
            className="table-wrap"
            tabIndex={0}
            role="region"
            aria-label="Assigned students"
          >
            <table>
              <thead>
                <tr>
                  <th>Student</th>
                  <th>Preference rank</th>
                  <th>Outcome</th>
                </tr>
              </thead>
              <tbody>
                {items.map((row) => (
                  <tr key={row.student_id}>
                    <td>{row.student_name ?? row.student_id}</td>
                    <td>{row.preference_rank}</td>
                    <td>
                      <Badge tone="green">Assigned</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Empty title="No students assigned" />
        )}
      </Panel>
    </>
  );
}
