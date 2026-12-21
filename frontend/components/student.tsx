"use client";

import { FormEvent, KeyboardEvent, useEffect, useRef, useState } from "react";
import { GripVertical } from "lucide-react";
import {
  Account,
  Cycle,
  ItemList,
  Preferences,
  Proposal,
  Recommendation,
  Recommendations,
  Supervisor,
  closed,
  cyclePath,
  errorMessage,
  formatTime,
  optional,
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
import Results from "./results";

export default function StudentWorkspace({
  token,
  cycle,
  account,
  tab,
  navigate,
}: {
  token: string;
  cycle: Cycle;
  account: Account;
  tab: string;
  navigate: (tab: string) => void;
}) {
  const [proposal, setProposal] = useState<Proposal | null>(null);
  const [title, setTitle] = useState("");
  const [abstract, setAbstract] = useState("");
  const [keywords, setKeywords] = useState<string[]>([]);
  const [keywordInput, setKeywordInput] = useState("");
  const [recommendations, setRecommendations] =
    useState<Recommendations | null>(null);
  const [recommendationsLoading, setRecommendationsLoading] = useState(false);
  const [recommendationError, setRecommendationError] = useState<string | null>(
    null,
  );
  const [supervisors, setSupervisors] = useState<Supervisor[]>([]);
  const [accepted, setAccepted] = useState<Preferences>({
    supervisor_ids: [],
    accepted_at: null,
  });
  const [draft, setDraft] = useState<string[]>([]);
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [dragOverIndex, setDragOverIndex] = useState<number | null>(null);
  const [selectedProfile, setSelectedProfile] = useState<Recommendation | null>(
    null,
  );
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const keywordInputRef = useRef<HTMLInputElement>(null);

  const readOnly = closed(cycle);
  const path = (value: string) => cyclePath(cycle, value);
  const dirty = draft.join(",") !== accepted.supervisor_ids.join(",");

  async function refreshRecommendations(submitted: boolean) {
    setRecommendationError(null);
    setRecommendations(null);
    if (submitted) {
      setRecommendationsLoading(true);
      try {
        setRecommendations(
          await request<Recommendations>(path("/recommendations/me"), token),
        );
      } catch (err) {
        setRecommendationError(errorMessage(err));
      } finally {
        setRecommendationsLoading(false);
      }
    }
    setSupervisors(
      (await request<ItemList<Supervisor>>(path("/supervisors"), token)).items,
    );
  }

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const [stored, prefs] = await Promise.all([
        optional(
          request<Proposal>(path("/proposal/me"), token),
          "proposal_not_found",
        ),
        request<Preferences>(path("/preferences/me"), token),
      ]);
      setProposal(stored);
      setTitle(stored?.title ?? "");
      setAbstract(stored?.abstract ?? "");
      setKeywords(stored?.keywords ?? []);
      setKeywordInput("");
      setAccepted(prefs);
      setDraft(prefs.supervisor_ids);
      await refreshRecommendations(stored?.status === "submitted");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [cycle.id, token]);

  function addKeywordFromInput(raw: string) {
    const parts = raw
      .split(",")
      .map((part) => part.trim())
      .filter(Boolean);
    if (!parts.length) return;
    setKeywords((current) => {
      const next = [...current];
      for (const item of parts) {
        if (next.length >= 10) break;
        if (!next.some((existing) => existing.toLowerCase() === item.toLowerCase())) {
          next.push(item);
        }
      }
      return next;
    });
    setKeywordInput("");
  }

  function handleKeywordKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.nativeEvent.isComposing) return;
    if (event.key === "Enter" || event.key === ",") {
      event.preventDefault();
      addKeywordFromInput(keywordInput);
    } else if (
      event.key === "Backspace" &&
      keywordInput === "" &&
      keywords.length > 0
    ) {
      setKeywords((current) => current.slice(0, -1));
    }
  }

  function removeKeyword(index: number) {
    setKeywords((current) => current.filter((_, i) => i !== index));
  }

  async function persist(submit: boolean) {
    setBusy(true);
    setError(null);
    setSuccess(null);
    const pendingKeywords = keywordInput
      .split(",")
      .map((part) => part.trim())
      .filter(Boolean);
    const finalKeywords = [...keywords];
    for (const item of pendingKeywords) {
      if (finalKeywords.length >= 10) break;
      if (!finalKeywords.some((k) => k.toLowerCase() === item.toLowerCase())) {
        finalKeywords.push(item);
      }
    }
    if (pendingKeywords.length) {
      setKeywords(finalKeywords);
      setKeywordInput("");
    }
    try {
      const saved = await request<Proposal>(
        path("/proposal/me"),
        token,
        "PUT",
        { title, abstract, keywords: finalKeywords },
      );
      setProposal(saved);
      const result = submit
        ? await request<Proposal>(path("/proposal/me/submit"), token, "POST")
        : saved;
      setProposal(result);
      setSuccess(submit ? "Proposal submitted." : "Draft saved.");
      await refreshRecommendations(submit);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  function add(id: string) {
    setDraft((current) =>
      current.includes(id) || current.length >= 5 ? current : [...current, id],
    );
    setSuccess(null);
  }

  function move(position: number, direction: number) {
    setDraft((current) => {
      const next = [...current];
      const target = position + direction;
      if (target < 0 || target >= next.length) return current;
      [next[position], next[target]] = [next[target], next[position]];
      return next;
    });
    setSuccess(null);
  }

  function reorder(from: number, to: number) {
    if (from === to || from < 0 || to < 0) return;
    setDraft((current) => {
      const next = [...current];
      const [item] = next.splice(from, 1);
      next.splice(to, 0, item);
      return next;
    });
    setSuccess(null);
  }

  async function submitPreferences() {
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      const result = await request<Preferences>(
        path("/preferences/me"),
        token,
        "PUT",
        { supervisor_ids: draft },
      );
      setAccepted(result);
      setDraft(result.supervisor_ids);
      setSuccess("Preferences accepted.");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  if (tab === "result")
    return <Results token={token} cycle={cycle} account={account} />;
  if (loading) return <Busy />;

  const recommendedSupervisors = supervisors.filter((s) => s.recommended);
  const otherSupervisors = supervisors.filter((s) => !s.recommended);

  return tab === "preferences" ? (
    <>
      <PageHeading
        title="Preferences"
        description="Rank the supervisors you would like to work with. Allocation runs after the deadline."
        meta={
          <span>
            Preference deadline:{" "}
            {formatTime(cycle.preference_deadline, cycle.time_zone)} (
            {cycle.time_zone})
          </span>
        }
      />
      <Notice message={success} tone="success" />
      {readOnly && (
        <Notice
          message="Submissions are closed. Your last accepted list is displayed."
          tone="info"
        />
      )}
      <div className="two-columns">
        <Panel
          title="My preference list"
          subtitle="Drag a row or use the buttons to reorder. Choose 1 to 5 supervisors."
          action={
            <Badge
              tone={
                dirty ? "amber" : accepted.accepted_at ? "green" : "neutral"
              }
            >
              Status:{" "}
              {dirty
                ? "Not submitted"
                : accepted.accepted_at
                  ? "Submitted"
                  : "Not submitted"}
            </Badge>
          }
        >
          <div className="rank-list">
            {draft.map((id, index) => {
              const sup = supervisors.find((item) => item.id === id);
              const labelName = sup?.name ?? id;
              return (
                <div
                  className={`rank-row ${dragIndex === index ? "dragging" : ""} ${dragOverIndex === index ? "drag-over" : ""}`}
                  key={id}
                  draggable={!readOnly && !busy}
                  onDragStart={() => setDragIndex(index)}
                  onDragOver={(e) => {
                    e.preventDefault();
                    if (dragOverIndex !== index) setDragOverIndex(index);
                  }}
                  onDragLeave={() => {
                    if (dragOverIndex === index) setDragOverIndex(null);
                  }}
                  onDrop={(e) => {
                    e.preventDefault();
                    if (dragIndex !== null) reorder(dragIndex, index);
                    setDragIndex(null);
                    setDragOverIndex(null);
                  }}
                  onDragEnd={() => {
                    setDragIndex(null);
                    setDragOverIndex(null);
                  }}
                >
                  <span className="rank-circle">{index + 1}</span>
                  <span className="drag-handle" aria-hidden="true">
                    <GripVertical size={16} />
                  </span>
                  <div className="grow min-w-0">
                    <strong>{labelName}</strong>
                    <small>
                      {sup
                        ? sup.score !== null
                          ? `Similarity ${sup.score.toFixed(2)}, capacity ${sup.capacity}`
                          : `Capacity ${sup.capacity}`
                        : "No longer eligible"}
                    </small>
                  </div>
                  <div className="rank-actions">
                    <button
                      type="button"
                      className="button secondary compact"
                      aria-label={`Move ${labelName} up`}
                      disabled={readOnly || index === 0 || busy}
                      onClick={() => move(index, -1)}
                    >
                      Up
                    </button>
                    <button
                      type="button"
                      className="button secondary compact"
                      aria-label={`Move ${labelName} down`}
                      disabled={readOnly || index === draft.length - 1 || busy}
                      onClick={() => move(index, 1)}
                    >
                      Down
                    </button>
                    <button
                      type="button"
                      className="button secondary compact"
                      aria-label={`Remove ${labelName}`}
                      disabled={readOnly || busy}
                      onClick={() => {
                        setDraft((value) =>
                          value.filter((item) => item !== id),
                        );
                        setSuccess(null);
                      }}
                    >
                      Remove
                    </button>
                  </div>
                </div>
              );
            })}
            {Array.from({ length: 5 - draft.length }, (_, index) => (
              <div className="rank-row empty-slot" key={`empty-${index}`}>
                <span className="rank-circle">{draft.length + index + 1}</span>
                <span>Empty slot. Add a supervisor from the list on the right.</span>
              </div>
            ))}
          </div>

          {error && (
            <div className="validation-box mt-4" role="alert">
              <strong>{error}</strong>
            </div>
          )}

          <div className="panel-footer">
            <button
              type="button"
              className="button primary"
              disabled={readOnly || busy || draft.length === 0}
              onClick={submitPreferences}
            >
              Submit preferences
            </button>
            <small>
              {accepted.accepted_at
                ? `Last accepted ${formatTime(accepted.accepted_at, cycle.time_zone)}. Submitting replaces your previous list until the deadline.`
                : "Submitting replaces your previous list until the deadline."}
            </small>
          </div>
        </Panel>

        <Panel
          title="Eligible supervisors"
          subtitle="Recommended first, then all other eligible supervisors."
        >
          {supervisors.length === 0 ? (
            <Empty title="No eligible supervisors">
              Approved supervisors with capacity greater than zero will appear
              here.
            </Empty>
          ) : (
            <>
              {recommendedSupervisors.length > 0 && (
                <>
                  <h3 className="group-heading">Recommended for your proposal</h3>
                  <div className="supervisor-list">
                    {recommendedSupervisors.map((sup) => {
                      const isAdded = draft.includes(sup.id);
                      return (
                        <div className="supervisor-row" key={sup.id}>
                          <div className="grow min-w-0">
                            <strong>{sup.name}</strong>
                            <small>
                              {sup.score !== null
                                ? `Similarity ${sup.score.toFixed(2)}, capacity ${sup.capacity}`
                                : `Capacity ${sup.capacity}`}
                            </small>
                          </div>
                          <button
                            type="button"
                            className="button tinted compact"
                            disabled={
                              readOnly || busy || isAdded || draft.length === 5
                            }
                            onClick={() => add(sup.id)}
                          >
                            {isAdded ? "Added" : "Add"}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </>
              )}

              {otherSupervisors.length > 0 && (
                <>
                  <h3 className="group-heading">Other eligible supervisors</h3>
                  <div className="supervisor-list">
                    {otherSupervisors.map((sup) => {
                      const isAdded = draft.includes(sup.id);
                      return (
                        <div className="supervisor-row" key={sup.id}>
                          <div className="grow min-w-0">
                            <strong>{sup.name}</strong>
                            <small>Capacity {sup.capacity}</small>
                          </div>
                          <button
                            type="button"
                            className="button tinted compact"
                            disabled={
                              readOnly || busy || isAdded || draft.length === 5
                            }
                            onClick={() => add(sup.id)}
                          >
                            {isAdded ? "Added" : "Add"}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </>
              )}

              <p className="model-note">
                Supervisors with an approved capacity of zero are not listed.
                {recommendations && (
                  <>
                    <br />
                    Scores come from model {recommendations.model_version}.
                  </>
                )}
              </p>
            </>
          )}
        </Panel>
      </div>
    </>
  ) : (
    <>
      <PageHeading
        title="Thesis proposal"
        description="Describe your topic. MAS compares it with supervisor research profiles."
        meta={
          <span>
            Submission deadline:{" "}
            {formatTime(cycle.preference_deadline, cycle.time_zone)} (
            {cycle.time_zone})
          </span>
        }
      />
      <Notice message={success} tone="success" />
      {readOnly && (
        <Notice
          message="The cycle is closed for proposal changes."
          tone="info"
        />
      )}
      <div className="two-columns proposal-columns">
        <Panel
          title="Proposal details"
          action={
            <Badge tone={proposal?.status === "submitted" ? "green" : "neutral"}>
              Status: {proposal?.status === "submitted" ? "Submitted" : "Draft"}
            </Badge>
          }
        >
          <form
            className="form-stack"
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void persist(true);
            }}
          >
            <div className="field">
              <label htmlFor="proposal-title">Title</label>
              <input
                id="proposal-title"
                name="title"
                value={title}
                disabled={readOnly || busy}
                onChange={(event) => setTitle(event.target.value)}
                minLength={5}
                maxLength={200}
                required
                aria-describedby="title-hint"
                placeholder="Working title of your thesis"
              />
              <div className="field-meta" id="title-hint">
                <span>5 to 200 characters</span>
                <span>{title.length} / 200</span>
              </div>
            </div>

            <div className="field">
              <label htmlFor="proposal-abstract">Abstract</label>
              <textarea
                id="proposal-abstract"
                name="abstract"
                value={abstract}
                disabled={readOnly || busy}
                onChange={(event) => setAbstract(event.target.value)}
                minLength={100}
                maxLength={5000}
                required
                rows={8}
                aria-describedby="abstract-hint"
                placeholder="Describe the problem, the method you plan to use and the result you expect."
              />
              <div className="field-meta" id="abstract-hint">
                <span>100 to 5,000 characters</span>
                <span>{abstract.length.toLocaleString()} / 5,000</span>
              </div>
            </div>

            <div className="field">
              <label htmlFor="proposal-keywords">Keywords</label>
              <div
                className={`chip-input-box ${readOnly || busy ? "disabled" : ""}`}
                onClick={() => keywordInputRef.current?.focus()}
              >
                {keywords.map((kw, index) => (
                  <span className="keyword-chip" key={`${kw}-${index}`}>
                    <span>{kw}</span>
                    {!readOnly && (
                      <button
                        type="button"
                        aria-label={`Remove keyword ${kw}`}
                        disabled={busy}
                        onClick={(e) => {
                          e.stopPropagation();
                          removeKeyword(index);
                        }}
                      >
                        ×
                      </button>
                    )}
                  </span>
                ))}
                {!readOnly && keywords.length < 10 && (
                  <input
                    ref={keywordInputRef}
                    id="proposal-keywords"
                    name="keywords"
                    type="text"
                    className="chip-inline-input"
                    value={keywordInput}
                    disabled={busy}
                    onChange={(event) => setKeywordInput(event.target.value)}
                    onKeyDown={handleKeywordKeyDown}
                    onBlur={() => {
                      if (keywordInput.trim()) addKeywordFromInput(keywordInput);
                    }}
                    aria-describedby="keywords-hint"
                    placeholder="Add keyword, press Enter"
                  />
                )}
              </div>
              <div className="field-meta" id="keywords-hint">
                <span>1 to 10 keywords</span>
                <span>{keywords.length} of 10</span>
              </div>
            </div>

            <div className="form-actions-row">
              <div className="form-actions-group">
                <button
                  className="button secondary"
                  type="button"
                  disabled={readOnly || busy}
                  onClick={() => persist(false)}
                >
                  Save draft
                </button>
                <button
                  className="button primary"
                  disabled={readOnly || busy}
                  type="submit"
                >
                  Submit proposal
                </button>
              </div>
              <small>
                {proposal?.submitted_at
                  ? `Submitted ${formatTime(proposal.submitted_at, cycle.time_zone)}`
                  : proposal
                    ? "Draft saved"
                    : ""}
              </small>
            </div>

            {error && (
              <div className="validation-box" role="alert">
                <strong>{error}</strong>
              </div>
            )}
          </form>
        </Panel>

        <Panel
          title="Recommended supervisors"
          subtitle="Up to five, ranked by similarity. Shown after you submit."
        >
          <Notice message={recommendationError} />
          {recommendationsLoading ? (
            <Busy label="Calculating topic matches…" />
          ) : recommendationError ? (
            <button
              type="button"
              className="button secondary"
              onClick={() =>
                refreshRecommendations(true).catch((err) =>
                  setRecommendationError(errorMessage(err)),
                )
              }
              disabled={busy}
            >
              Retry recommendations
            </button>
          ) : recommendations === null ? (
            <Empty title="Submit your proposal to see matches">
              Topic similarity scores will appear here once your proposal is
              submitted.
            </Empty>
          ) : recommendations.items.length === 0 ? (
            <Empty title="No eligible supervisors" />
          ) : (
            <>
              <div className="recommendation-list">
                {recommendations.items.map((item, idx) => {
                  const isAdded = draft.includes(item.supervisor.id);
                  return (
                    <div className="recommendation-card" key={item.supervisor.id}>
                      <div className="score-ring-wrap">
                        <span className="score-ring">
                          {item.score.toFixed(2)}
                        </span>
                        <span className="score-ring-label">similarity</span>
                      </div>
                      <div className="recommendation-content">
                        <h3>
                          {idx + 1}. {item.supervisor.name}
                        </h3>
                        <div className="tag-list">
                          {item.supervisor.research_areas.map((area) => (
                            <span className="tag" key={area}>
                              {area}
                            </span>
                          ))}
                        </div>
                        <div className="recommendation-footer">
                          <span className="recommendation-capacity">
                            Capacity: {item.capacity}
                          </span>
                          <div className="recommendation-actions">
                            <button
                              type="button"
                              className="button secondary compact"
                              onClick={() => setSelectedProfile(item)}
                            >
                              View profile
                            </button>
                            <button
                              type="button"
                              className="button tinted compact"
                              disabled={
                                readOnly ||
                                busy ||
                                isAdded ||
                                draft.length === 5
                              }
                              onClick={() => {
                                add(item.supervisor.id);
                                navigate("preferences");
                              }}
                            >
                              {isAdded ? "Added" : "Add to my list"}
                            </button>
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="mt-4">
                <button
                  type="button"
                  className="link-button"
                  onClick={() => navigate("preferences")}
                >
                  Show all eligible supervisors
                </button>
              </div>
              <p className="model-note">
                {recommendations.score_note}
                <br />
                Scores come from model {recommendations.model_version}.
              </p>
            </>
          )}
        </Panel>
      </div>

      <ModalDialog
        open={selectedProfile !== null}
        title={selectedProfile?.supervisor.name ?? "Supervisor profile"}
        onClose={() => setSelectedProfile(null)}
        footer={
          selectedProfile && (
            <>
              <button
                type="button"
                className="button secondary"
                onClick={() => setSelectedProfile(null)}
              >
                Close
              </button>
              <button
                type="button"
                className="button primary"
                disabled={
                  readOnly ||
                  busy ||
                  draft.includes(selectedProfile.supervisor.id) ||
                  draft.length === 5
                }
                onClick={() => {
                  add(selectedProfile.supervisor.id);
                  setSelectedProfile(null);
                  navigate("preferences");
                }}
              >
                {draft.includes(selectedProfile.supervisor.id)
                  ? "Already in my list"
                  : "Add to my list"}
              </button>
            </>
          )
        }
      >
        {selectedProfile && (
          <div className="stack">
            <div className="flex items-center gap-4">
              <div className="score-ring-wrap">
                <span className="score-ring">
                  {selectedProfile.score.toFixed(2)}
                </span>
                <span className="score-ring-label">similarity</span>
              </div>
              <div>
                <p className="m-0 font-semibold">
                  Approved capacity: {selectedProfile.capacity} students
                </p>
                <p className="muted text-xs mt-1 mb-0">
                  A similarity score is not a probability of acceptance.
                </p>
              </div>
            </div>
            <div>
              <h3 className="group-heading">Research areas</h3>
              <div className="tag-list">
                {selectedProfile.supervisor.research_areas.map((area) => (
                  <span className="tag" key={area}>
                    {area}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}
      </ModalDialog>
    </>
  );
}
