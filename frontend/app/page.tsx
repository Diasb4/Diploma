"use client";

import { FormEvent, useEffect, useState } from "react";
import { LogOut, Menu, X } from "lucide-react";
import {
  Account,
  Cycle,
  Role,
  errorMessage,
  optional,
  request,
} from "@/services/api";
import { Busy, Empty, Notice, PageHeading, Panel, initials } from "@/components/ui";
import StudentWorkspace from "@/components/student";
import SupervisorWorkspace from "@/components/supervisor";
import CoordinatorWorkspace, { CreateCycle } from "@/components/coordinator";

const sessionKey = "mas-session-token";
const navigation: Record<Role, { id: string; label: string }[]> = {
  student: [
    { id: "proposal", label: "Proposal" },
    { id: "preferences", label: "Preferences" },
    { id: "result", label: "Results" },
  ],
  supervisor: [
    { id: "profile", label: "Research profile" },
    { id: "result", label: "Assigned students" },
  ],
  coordinator: [
    { id: "setup", label: "Cycle setup" },
    { id: "allocation", label: "Allocation" },
    { id: "audit", label: "Audit log" },
  ],
};
type Session = { token: string; account: Account };

function Login({ onLogin }: { onLogin: (session: Session) => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const response = await request<{
        access_token: string;
        account: Account;
      }>("/auth/login", undefined, "POST", { username, password });
      onLogin({ token: response.access_token, account: response.account });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-layout">
      <header className="login-topbar">
        <span className="site-logo">MAS</span>
        <span className="muted text-xs">
          Multi-Criteria Academic Supervisor Assignment System
        </span>
      </header>
      <main className="login-main">
        <div className="login-card">
          <h2>Sign in to MAS</h2>
          <p>Use your assigned student, supervisor or coordinator account.</p>
          <Notice message={error} />
          <form className="form-stack" onSubmit={submit}>
            <label className="field">
              <span>Username</span>
              <input
                name="username"
                value={username}
                autoComplete="username"
                autoCorrect="off"
                autoCapitalize="none"
                spellCheck={false}
                onChange={(event) => setUsername(event.target.value)}
                required
                placeholder="Enter your username"
              />
            </label>
            <label className="field">
              <span>Password</span>
              <input
                name="password"
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                placeholder="Enter your password"
              />
            </label>
            <button
              className="button primary w-full"
              disabled={busy}
              type="submit"
            >
              {busy ? "Signing in…" : "Sign in"}
            </button>
          </form>
        </div>
      </main>
      <footer className="login-footer">
        Astana IT University · Diploma project
      </footer>
    </div>
  );
}

export default function Home() {
  const [session, setSession] = useState<Session | null>(null);
  const [initializing, setInitializing] = useState(true);
  const [cycle, setCycle] = useState<Cycle | null>(null);
  const [cycleLoading, setCycleLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState("proposal");
  const [mobileNav, setMobileNav] = useState(false);

  function openSession(value: Session) {
    sessionStorage.setItem(sessionKey, value.token);
    setSession(value);
    setCycle(null);
    setTab(navigation[value.account.role][0].id);
    setCycleLoading(true);
    setError(null);
  }

  function clearSession() {
    sessionStorage.removeItem(sessionKey);
    setSession(null);
    setCycle(null);
    setError(null);
    setMobileNav(false);
  }

  useEffect(() => {
    const token = sessionStorage.getItem(sessionKey);
    if (!token) {
      setInitializing(false);
      return;
    }
    request<Account>("/auth/me", token)
      .then((account) => openSession({ token, account }))
      .catch(clearSession)
      .finally(() => setInitializing(false));
  }, []);

  useEffect(() => {
    window.addEventListener("mas-session-expired", clearSession);
    return () =>
      window.removeEventListener("mas-session-expired", clearSession);
  }, []);

  async function refreshCycle() {
    if (!session) return;
    try {
      setCycle(
        await optional(
          request<Cycle>("/cycles/current", session.token),
          "cycle_not_found",
        ),
      );
      setError(null);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setCycleLoading(false);
    }
  }

  useEffect(() => {
    if (session) void refreshCycle();
  }, [session?.token]);

  async function logout() {
    if (session) {
      try {
        await request("/auth/logout", session.token, "POST");
      } catch {
        /* Clear the browser session even if the server is unavailable. */
      }
    }
    clearSession();
  }

  function navigate(value: string) {
    setTab(value);
    setMobileNav(false);
    window.scrollTo({ top: 0 });
  }

  function onCreated(value: Cycle) {
    setCycle(value);
    navigate("setup");
  }

  if (initializing) {
    return (
      <div className="full-screen-center">
        <Busy />
      </div>
    );
  }
  if (!session) return <Login onLogin={openSession} />;

  const role: Role = session.account.role;
  const pages = navigation[role];

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <span className="site-logo">MAS</span>

          <nav
            className={`site-nav ${mobileNav ? "open" : ""}`}
            aria-label="Primary"
          >
            <ul className="nav-links">
              {pages.map((page) => (
                <li key={page.id}>
                  <button
                    type="button"
                    className="nav-link"
                    aria-current={tab === page.id ? "page" : undefined}
                    onClick={() => navigate(page.id)}
                  >
                    {page.label}
                  </button>
                </li>
              ))}
            </ul>
            <div className="mobile-nav-footer">
              <div className="flex items-center gap-2 min-w-0">
                <span className="user-avatar" aria-hidden="true">
                  {initials(session.account.name)}
                </span>
                <div className="min-w-0">
                  <strong className="block text-xs truncate">
                    {session.account.name}
                  </strong>
                  <span className="muted text-xs capitalize">{role}</span>
                </div>
              </div>
              <button
                type="button"
                className="button secondary compact"
                onClick={logout}
              >
                Sign out
              </button>
            </div>
          </nav>

          <div className="header-account">
            <span className="role-pill">{role}</span>
            <span
              className="user-avatar"
              title={session.account.name}
              aria-hidden="true"
            >
              {initials(session.account.name)}
            </span>
            <button type="button" className="header-signout" onClick={logout}>
              <LogOut size={14} aria-hidden="true" />
              <span>Sign out</span>
            </button>
          </div>

          <button
            type="button"
            className="mobile-menu-btn"
            aria-label={mobileNav ? "Close menu" : "Open menu"}
            aria-expanded={mobileNav}
            onClick={() => setMobileNav((v) => !v)}
          >
            {mobileNav ? (
              <X size={18} aria-hidden="true" />
            ) : (
              <Menu size={18} aria-hidden="true" />
            )}
          </button>
        </div>
      </header>

      <main className="content">
        <Notice message={error} />
        {cycleLoading ? (
          <Busy />
        ) : !cycle ? (
          role === "coordinator" ? (
            <>
              <PageHeading
                title="Cycle setup"
                description="Create the first allocation cycle to enroll participants."
              />
              <CreateCycle token={session.token} onCreated={onCreated} />
            </>
          ) : (
            <>
              <PageHeading
                title="No active cycle"
                description="Your coordinator will enroll you when a cycle is available."
              />
              <Panel title="Allocation cycle">
                <Empty title="Awaiting enrollment" />
                <div className="mt-4 flex justify-center">
                  <button
                    type="button"
                    className="button secondary"
                    onClick={refreshCycle}
                  >
                    Refresh
                  </button>
                </div>
              </Panel>
            </>
          )
        ) : (
          <>
            {role === "student" && (
              <StudentWorkspace
                key={cycle.id}
                token={session.token}
                cycle={cycle}
                account={session.account}
                tab={tab}
                navigate={navigate}
              />
            )}
            {role === "supervisor" && (
              <SupervisorWorkspace
                key={cycle.id}
                token={session.token}
                cycle={cycle}
                account={session.account}
                tab={tab}
              />
            )}
            {role === "coordinator" && (
              <CoordinatorWorkspace
                key={cycle.id}
                token={session.token}
                cycle={cycle}
                tab={tab}
                navigate={navigate}
                refreshCycle={refreshCycle}
                onCreated={onCreated}
              />
            )}
          </>
        )}
      </main>
    </div>
  );
}
