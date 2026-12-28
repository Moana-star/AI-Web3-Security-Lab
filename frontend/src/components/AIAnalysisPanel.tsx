import { useState } from "react";
import { Bot, LoaderCircle, LockKeyhole, ShieldCheck, XCircle } from "lucide-react";

type EventOption = { id: string; target: string; event_type: string; severity: string };
type Props = { events: EventOption[]; apiBase: string; onAuthenticated: (token: string) => void };

export default function AIAnalysisPanel({ events, apiBase, onAuthenticated }: Props) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState("");
  const [selectedId, setSelectedId] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function signIn() {
    setBusy(true); setError(""); setNotice("");
    try {
      const response = await fetch(`${apiBase}/api/v1/auth/token/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
      });
      const data = await response.json();
      if (!response.ok || !data.token) throw new Error(data.non_field_errors?.[0] || "Sign-in failed. Check credentials and backend availability.");
      setToken(data.token);
      onAuthenticated(data.token);
      setPassword("");
      setNotice("Authenticated. Token is held in page memory only.");
    } catch (e) { setError(e instanceof Error ? e.message : "Could not authenticate."); }
    finally { setBusy(false); }
  }

  async function analyze() {
    if (!token || !selectedId) return;
    setBusy(true); setError(""); setNotice(""); setAnalysis("");
    try {
      const response = await fetch(`${apiBase}/api/v1/events/${selectedId}/ai-analysis/`, {
        method: "POST", headers: { Authorization: `Token ${token}`, "Content-Type": "application/json" },
        body: "{}"
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || `AI request failed (${response.status}).`);
      setAnalysis(data.analysis);
      setNotice("AI explanation received. Human review is still required.");
    } catch (e) { setError(e instanceof Error ? e.message : "AI analysis failed."); }
    finally { setBusy(false); }
  }

  return <section id="ai" className="panel ai-panel" style={{padding:24, marginBottom:24}}>
    <div className="panel-title"><div className="panel-icon"><Bot size={18}/></div><div><h2>AI Analysis</h2><p>Analyst/admin sign-in · server-side Groq key · advisory output only</p></div></div>
    {!token ? <div className="connection-controls">
      <input aria-label="Analyst username" value={username} onChange={e=>setUsername(e.target.value)} placeholder="Django username" autoComplete="username"/>
      <input aria-label="Analyst password" type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Password" autoComplete="current-password"/>
      <button className="button secondary" type="button" onClick={()=>void signIn()} disabled={busy||!username||!password}>{busy?<LoaderCircle size={15} className="spin"/>:<LockKeyhole size={15}/>} Sign in</button>
    </div> : <div className="connection-controls">
      <span className="status-pill"><ShieldCheck size={13}/> Analyst token active in memory</span>
      <select aria-label="Select security event for AI analysis" value={selectedId} onChange={e=>setSelectedId(e.target.value)}>
        <option value="">Select an event to explain</option>
        {events.map(event=><option key={event.id} value={event.id}>{event.target} · {event.event_type} · {event.severity}</option>)}
      </select>
      <button className="button primary" type="button" onClick={()=>void analyze()} disabled={busy||!selectedId}>{busy?<LoaderCircle size={15} className="spin"/>:<Bot size={15}/>} Explain event</button>
      <button className="button ghost" type="button" onClick={()=>{setToken("");onAuthenticated("");setAnalysis("");setNotice("Signed out of AI analysis.");}}>Sign out</button>
    </div>}
    {error&&<div className="feedback error"><XCircle size={14}/>{error}</div>}
    {notice&&<div className="feedback success">{notice}</div>}
    {analysis&&<div className="method-note" style={{marginTop:16, whiteSpace:"pre-wrap"}}><Bot size={15}/><span><b>Model explanation · verify before acting</b>{analysis}</span></div>}
    <p className="form-footnote">The token is not saved to browser storage. Only the selected event's allowlisted fields are sent to the AI provider. No scanning, command execution or blockchain transactions occur.</p>
  </section>;
}
