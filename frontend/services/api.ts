export type Role = "student" | "supervisor" | "coordinator";
export type Account = { id: string; name: string; role: Role };
export type Cycle = {
  id: string;
  name: string;
  status: "open" | "frozen" | "published";
  preference_deadline: string;
  time_zone: string;
  inputs_frozen: boolean;
  inputs_frozen_at: string | null;
};
export type Proposal = {
  title: string;
  abstract: string;
  keywords: string[];
  status: "draft" | "submitted";
  submitted_at: string | null;
};
export type Preferences = {
  supervisor_ids: string[];
  accepted_at: string | null;
};
export type Supervisor = {
  id: string;
  name: string;
  capacity: number;
  recommended: boolean;
  score: number | null;
};
export type Recommendation = {
  rank: number;
  score: number;
  capacity: number;
  supervisor: { id: string; name: string; research_areas: string[] };
};
export type Recommendations = {
  state: "ok" | "no_candidates";
  model_version: string;
  score_note: string;
  items: Recommendation[];
};
export type Profile = {
  research_areas: string[];
  publications_text: string;
  proposed_capacity: number;
  approved_capacity: number | null;
};
export type Capacity = {
  supervisor_id: string;
  name: string;
  proposed_capacity: number | null;
  approved_capacity: number | null;
};
export type Policy = {
  version: string;
  approved: boolean;
  topic_weight: number;
  preference_weight: number;
  gpa_weight: number;
  gpa_enabled: boolean;
};
export type Readiness = {
  can_run: boolean;
  capacities: { ok: boolean; approved: number; total: number };
  ranking_policy: { ok: boolean; version: string | null };
  snapshot: {
    ok: boolean;
    id: string | null;
    frozen_at: string | null;
    eligible_students: number | null;
    ineligible_students: number | null;
  };
};
export type Assignment = {
  student_id: string;
  student_name?: string;
  supervisor_id: string | null;
  supervisor_name?: string;
  preference_rank: number | null;
  outcome: "assigned" | "unmatched" | "ineligible";
  reason: string | null;
};
export type Run = {
  run_id: string;
  status: "draft" | "failed" | "published";
  snapshot_id: string;
  policy_version: string;
  model_version: string;
  algorithm_version: string;
  failure_reason?: string;
  published_at?: string;
  published_by?: string;
  published_version?: number;
  summary?: {
    eligible_students: number;
    assigned: number;
    unmatched: number;
    first_choice_satisfaction: {
      value: number | null;
      numerator: number;
      denominator: number;
    };
    quota_used: { used: number; capacity: number };
  };
  validations?: { check: string; passed: boolean }[];
};
export type QuotaUsage = {
  supervisor_id: string;
  name: string;
  assigned: number;
  capacity: number;
};
export type AuditEvent = {
  id: number;
  actor_id: string;
  action: string;
  entity_type: string;
  entity_id: string;
  version: string | null;
  occurred_at: string;
};
export type ItemList<T> = { items: T[] };
export type Paged<T> = ItemList<T> & {
  page: number;
  page_size: number;
  total: number;
};

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public fields: { field: string; message: string }[] = [],
  ) {
    super(message);
  }
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError)
    return [
      error.message,
      ...error.fields.map((f) => `${f.field}: ${f.message}`),
    ].join(" ");
  return error instanceof Error
    ? error.message
    : "An unexpected error occurred. Try again.";
}

export function absent(error: unknown, ...codes: string[]) {
  return error instanceof ApiError && codes.includes(error.code);
}

export async function request<T>(
  path: string,
  token?: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";
  let response: Response;
  try {
    response = await fetch(`/api/v1${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      503,
      "connection_failed",
      "The server is unavailable. Check the connection and try again.",
    );
  }
  if (!response.ok) {
    const result = await response.json().catch(() => null);
    if (response.status === 401 && token)
      window.dispatchEvent(new Event("mas-session-expired"));
    throw new ApiError(
      response.status,
      result?.error?.code ?? "request_failed",
      result?.error?.message ?? `Request failed (${response.status}).`,
      result?.error?.fields ?? [],
    );
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export function cyclePath(cycle: Cycle, path: string) {
  return `/cycles/${cycle.id}${path}`;
}
export function formatTime(
  value: string | null | undefined,
  timeZone?: string,
) {
  if (!value) return "—";
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    ...(timeZone ? { timeZone } : {}),
  }).format(new Date(value));
}
export function pretty(value: string) {
  return value.replaceAll("_", " ");
}
export function closed(cycle: Cycle) {
  return (
    cycle.inputs_frozen || Date.now() >= Date.parse(cycle.preference_deadline)
  );
}
export function parseList(value: string) {
  return value
    .split(/[,\n]/)
    .map((part) => part.trim())
    .filter(Boolean);
}

export async function optional<T>(
  promise: Promise<T>,
  ...codes: string[]
): Promise<T | null> {
  try {
    return await promise;
  } catch (error) {
    if (absent(error, ...codes)) return null;
    throw error;
  }
}
