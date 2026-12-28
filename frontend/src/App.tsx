import React, { useCallback,useEffect,useMemo,useState } from "react";
import OwnerVaultPanel from "./components/OwnerVaultPanel";
import AIAnalysisPanel from "./components/AIAnalysisPanel";
import { Activity,AlertTriangle,ArrowUpRight,Bot,Boxes,CheckCircle2,Clock3,Code2,Fingerprint,LoaderCircle,LockKeyhole,Network,RefreshCw,Shield,ShieldCheck,TerminalSquare,WalletCards,XCircle,History,ClipboardCheck } from "lucide-react";
type SecurityEvent={id:string;target:string;event_type:string;context:string;severity:"low"|"medium"|"high"|"critical";explanation:string;status:"open"|"reviewed";created_at:string};
type AuditEntry={id:number;previous_status:string;new_status:string;note:string;actor:string;created_at:string};
const API_BASE=import.meta.env.VITE_API_BASE_URL||"";
const labels:Record<string,string>={suspicious_payload:"Suspicious payload",repeated_auth_failures:"Repeated authentication failures",privilege_change:"Privilege change",unusual_traffic:"Unusual traffic",policy_violation:"Policy violation",informational:"Informational"};
export default function App(){
 const [apiKey,setApiKey]=useState("");const [events,setEvents]=useState<SecurityEvent[]>([]);const [target,setTarget]=useState("api.example.test");const [eventType,setEventType]=useState("repeated_auth_failures");const [context,setContext]=useState("Multiple rejected sign-in attempts were reported.");const [loading,setLoading]=useState(false);const [submitting,setSubmitting]=useState(false);const [error,setError]=useState("");const [notice,setNotice]=useState("");const [reviewBusyId,setReviewBusyId]=useState("");const [historyFor,setHistoryFor]=useState("");const [auditEntries,setAuditEntries]=useState<AuditEntry[]>([]);
 const headers=useMemo(()=>({"Authorization":`Token ${apiKey}`}),[apiKey]);
 const loadEvents=useCallback(async()=>{if(!apiKey.trim()){setError("Enter your Django analyst/researcher token to connect to protected event records.");return;}setLoading(true);setError("");try{const response=await fetch(`${API_BASE}/api/v1/events/`,{headers});if(!response.ok)throw new Error(response.status===403?"Token rejected or your account lacks a lab role.":`API request failed (${response.status}).`);setEvents(await response.json() as SecurityEvent[]);setNotice("Connected to the Django security-event API.");}catch(err){setError(err instanceof Error?err.message:"Could not reach the API.");}finally{setLoading(false);}},[apiKey,headers]);

 useEffect(()=>{if(apiKey.trim())void loadEvents();},[apiKey,loadEvents]);
 async function submitEvent(event:React.FormEvent<HTMLFormElement>){event.preventDefault();if(!apiKey.trim()){setError("Enter your Django token before submitting an event.");return;}setSubmitting(true);setError("");setNotice("");try{const response=await fetch(`${API_BASE}/api/v1/events/`,{method:"POST",headers:{...headers,"Content-Type":"application/json"},body:JSON.stringify({target,event_type:eventType,context})});const payload=await response.json();if(!response.ok){const detail=payload?.target?.[0]||payload?.event_type?.[0]||payload?.detail;throw new Error(typeof detail==="string"?detail:`Event submission failed (${response.status}).`);}setEvents(current=>[payload as SecurityEvent,...current].slice(0,100));setNotice("Event analyzed and saved. The explanation comes from the local ruleset.");}catch(err){setError(err instanceof Error?err.message:"Could not submit the event.");}finally{setSubmitting(false);}}
 async function updateReviewStatus(item:SecurityEvent){if(!apiKey.trim())return;const nextStatus=item.status==="open"?"reviewed":"open";setReviewBusyId(item.id);setError("");setNotice("");try{const response=await fetch(`${API_BASE}/api/v1/events/${item.id}/review/`,{method:"POST",headers:{...headers,"Content-Type":"application/json"},body:JSON.stringify({status:nextStatus,note:nextStatus==="reviewed"?"Reviewed in the analyst console.":"Reopened for further investigation."})});const payload=await response.json();if(!response.ok)throw new Error(payload?.detail||`Review update failed (${response.status}).`);setEvents(current=>current.map(row=>row.id===item.id?payload.event:row));setNotice(`Event status changed to ${nextStatus} and recorded in the audit history.`);if(historyFor===item.id)await loadHistory(item.id);}catch(err){setError(err instanceof Error?err.message:"Could not update review status.");}finally{setReviewBusyId("");}}
 async function loadHistory(eventId:string){if(!apiKey.trim())return;try{const response=await fetch(`${API_BASE}/api/v1/events/${eventId}/history/`,{headers});if(!response.ok)throw new Error(`History request failed (${response.status}).`);setAuditEntries(await response.json() as AuditEntry[]);setHistoryFor(eventId);}catch(err){setError(err instanceof Error?err.message:"Could not load audit history.");}}
 const elevated=events.filter(x=>x.severity==="high"||x.severity==="critical").length;const open=events.filter(x=>x.status==="open").length;
 return <div className="app-shell"><aside className="sidebar"><div className="brand"><div className="brand-mark"><ShieldCheck size={21}/></div><div><strong>SECURITY LAB</strong><span>AI · WEB3 · APPLICATION SECURITY</span></div></div><div className="workspace-label">WORKSPACE</div><nav className="nav-list"><a className="nav-item active" href="#overview"><Activity size={17}/>Overview<span className="nav-dot"/></a><a className="nav-item" href="#events"><AlertTriangle size={17}/>Security events</a><a className="nav-item" href="#ai"><Bot size={17}/>AI workflows<span className="soon">ROADMAP</span></a><a className="nav-item" href="#web3"><WalletCards size={17}/>Web3 security<span className="soon">ROADMAP</span></a></nav><div className="sidebar-bottom"><div className="secure-note"><LockKeyhole size={16}/><div><b>Local-first workspace</b><span>API access uses Django token authentication and role checks.</span></div></div><div className="profile"><div className="avatar">ML</div><div><b>Lab operator</b><span>Development environment</span></div><span className="online">●</span></div></div></aside>
 <main className="main-content" id="overview"><header className="topbar"><div>Workspace <span>/</span> Overview</div><div className="topbar-right"><span className="environment">● LOCAL ENVIRONMENT</span><button className="icon-button" onClick={()=>void loadEvents()} aria-label="Refresh events"><RefreshCw size={16}/></button></div></header>
 <section className="page-heading"><div><div className="eyebrow"><i/>ENGINEERING CONSOLE / 001</div><h1>Security operations</h1><p>Collect, classify and review security events with a transparent, testable workflow.</p></div><div className="heading-meta"><span>PLATFORM STATUS</span><b>● API READY WHEN CONNECTED</b></div></section>
 <section className="metrics-grid"><Metric icon={<Activity size={18}/>} label="EVENTS RECORDED" value={String(events.length).padStart(2,"0")} note="Persisted in local database"/><Metric icon={<AlertTriangle size={18}/>} label="ELEVATED SEVERITY" value={String(elevated).padStart(2,"0")} note="High and critical classifications" accent/><Metric icon={<Clock3 size={18}/>} label="OPEN FOR REVIEW" value={String(open).padStart(2,"0")} note="Awaiting analyst review"/><Metric icon={<ShieldCheck size={18}/>} label="RULE ENGINE" value="ACTIVE" note="Deterministic local rules"/></section>
 <AIAnalysisPanel events={events} apiBase={API_BASE} onAuthenticated={setApiKey}/><section className="connection-panel"><div className="panel-title"><div className="panel-icon"><Fingerprint size={18}/></div><div><h2>Connect to your lab</h2><p>The token stays in this page's memory and is not written to browser storage.</p></div></div><div className="connection-controls"><input aria-label="Lab API key" type="password" value={apiKey} onChange={e=>setApiKey(e.target.value)} placeholder="Paste your Django token" autoComplete="off"/><button className="button secondary" onClick={()=>void loadEvents()} disabled={loading||!apiKey.trim()}>{loading?<LoaderCircle className="spin" size={16}/>:<Network size={16}/>}Connect</button></div>{error&&<div className="feedback error"><XCircle size={15}/>{error}</div>}{notice&&<div className="feedback success"><CheckCircle2 size={15}/>{notice}</div>}</section>
 <div className="section-header" id="events"><div><div className="eyebrow">01 / DETECTION WORKFLOW</div><h2>Submit a security event</h2><p>Provide an observed event. The lab classifies the report; it does not scan or contact the target.</p></div><span className="section-tag"><TerminalSquare size={14}/>RULE-BASED ANALYSIS</span></div>
 <section className="work-grid"><form className="event-form panel" onSubmit={submitEvent}><div className="form-top"><div><span className="form-index">EVENT INTAKE / 01</span><h3>New event report</h3></div><span className="required">VALIDATED INPUT</span></div><label>ASSET / HOSTNAME<input required maxLength={253} value={target} onChange={e=>setTarget(e.target.value)} placeholder="service.example.test"/></label><label>EVENT CATEGORY<select value={eventType} onChange={e=>setEventType(e.target.value)}>{Object.entries(labels).map(([v,l])=><option key={v} value={v}>{l}</option>)}</select></label><label>ANALYST CONTEXT <span className="optional">OPTIONAL</span><textarea maxLength={1000} rows={4} value={context} onChange={e=>setContext(e.target.value)} placeholder="Describe the observation and evidence source..."/></label><button className="button primary" type="submit" disabled={submitting}>{submitting?<LoaderCircle size={16} className="spin"/>:<Shield size={16}/>}Analyze and record event<ArrowUpRight size={16}/></button><p className="form-footnote"><LockKeyhole size={13}/>Token-authenticated endpoint · Input validation · No active scanning</p></form>
 <div className="panel explanation-panel"><div className="panel-kicker"><Bot size={15}/>ANALYSIS PIPELINE</div><h3>From report to reviewable evidence.</h3><div className="pipeline"><PipelineStep number="01" title="Validate input" detail="Hostname, category and context are checked."/><PipelineStep number="02" title="Apply transparent rules" detail="A deterministic ruleset assigns severity and rationale."/><PipelineStep number="03" title="Persist the record" detail="The event and explanation are stored for review."/></div><div className="method-note"><Code2 size={15}/><span><b>Method disclosure</b>This release uses explicit Python rules, not a trained model or autonomous agent.</span></div></div></section>
 <section className="records-section panel"><div className="records-heading"><div><div className="eyebrow">02 / EVIDENCE REGISTER</div><h2>Recent security events</h2><p>Latest records returned by Django (maximum 100).</p></div><button className="button ghost" onClick={()=>void loadEvents()} disabled={loading}><RefreshCw size={15}/>Refresh</button></div>{events.length===0?<div className="empty-state"><div className="empty-icon"><Boxes size={22}/></div><b>No event records loaded</b><span>Connect with your lab API key, then submit a sample event to create the first record.</span></div>:<div className="table-wrap"><table><thead><tr><th>ASSET</th><th>EVENT</th><th>SEVERITY</th><th>STATUS</th><th>RECORDED</th></tr></thead><tbody>{events.map(item=><tr key={item.id}><td><b className="asset-name">{item.target}</b><small>{item.id.slice(0,8)}</small></td><td>{labels[item.event_type]||item.event_type}<small className="explanation">{item.explanation}</small></td><td><Severity value={item.severity}/></td><td><span className="status-pill">{item.status}</span><div className="row-actions"><button className="table-action" type="button" onClick={()=>void updateReviewStatus(item)} disabled={reviewBusyId===item.id}>{reviewBusyId===item.id?<LoaderCircle size={12} className="spin"/>:<ClipboardCheck size={12}/>} {item.status==="open"?"Mark reviewed":"Reopen"}</button><button className="table-action" type="button" onClick={()=>void loadHistory(item.id)}><History size={12}/> History</button></div></td><td className="date-cell">{new Date(item.created_at).toLocaleString()}</td></tr>)}</tbody></table></div>}{historyFor&&<div className="audit-panel"><div className="audit-heading"><b>Review history · {historyFor.slice(0,8)}</b><span>{auditEntries.length} recorded transition(s)</span></div>{auditEntries.length===0?<p>No review transitions have been recorded for this event.</p>:auditEntries.map(entry=><div className="audit-entry" key={entry.id}><span>{entry.previous_status} → {entry.new_status}</span><small>{entry.note||"No note provided"} · {entry.actor} · {new Date(entry.created_at).toLocaleString()}</small></div>)}</div>}</section>
 <section className="roadmap-grid" id="ai"><div className="roadmap-card"><div className="roadmap-icon"><Bot size={18}/></div><span className="soon">NEXT PHASE</span><h3>AI-assisted investigation</h3><p>Evidence-grounded summaries, bounded tool use and explicit human review. The authenticated AI endpoint is available to analyst and admin roles.</p></div><WalletPanel/><OwnerVaultPanel/></section><footer><span>AI · WEB3 · APPLICATION SECURITY LAB</span><span>BUILT FOR TRANSPARENT ENGINEERING</span></footer></main></div>;
}
function Metric({icon,label,value,note,accent=false}:{icon:React.ReactNode;label:string;value:string;note:string;accent?:boolean}){return <div className="metric-card"><div className="metric-top"><span>{icon}</span><small>{label}</small></div><strong className={accent?"metric-value accent":"metric-value"}>{value}</strong><p>{note}</p></div>}
function PipelineStep({number,title,detail}:{number:string;title:string;detail:string}){return <div className="pipeline-step"><span>{number}</span><div><b>{title}</b><p>{detail}</p></div></div>}
function Severity({value}:{value:SecurityEvent["severity"]}){return <span className={`severity ${value}`}><i/>{value}</span>}


type Eip1193Provider = {
 request(args:{method:string;params?:unknown[]|object}):Promise<unknown>;
 on?(event:"accountsChanged"|"chainChanged",listener:(value:unknown)=>void):void;
 removeListener?(event:"accountsChanged"|"chainChanged",listener:(value:unknown)=>void):void;
};
declare global { interface Window { ethereum?:Eip1193Provider } }

function WalletPanel(){
 const [account,setAccount]=useState("");
 const [chainId,setChainId]=useState("");
 const [walletError,setWalletError]=useState("");
 const [connecting,setConnecting]=useState(false);
 const provider=typeof window!=="undefined"?window.ethereum:undefined;
 const updateAccount=(value:unknown)=>setAccount(Array.isArray(value)&&typeof value[0]==="string"?value[0]:"");
 const updateChain=(value:unknown)=>setChainId(typeof value==="string"?value:"");
 useEffect(()=>{
  if(!provider?.on)return;
  const accountsChanged=(value:unknown)=>updateAccount(value);
  const chainChanged=(value:unknown)=>updateChain(value);
  provider.on("accountsChanged",accountsChanged);
  provider.on("chainChanged",chainChanged);
  void provider.request({method:"eth_accounts"}).then(updateAccount).catch(()=>{});
  void provider.request({method:"eth_chainId"}).then(updateChain).catch(()=>{});
  return ()=>{provider.removeListener?.("accountsChanged",accountsChanged);provider.removeListener?.("chainChanged",chainChanged);};
 },[provider]);
 async function connect(){
  if(!provider){setWalletError("No EIP-1193 wallet detected. Install or open MetaMask, then reload this page.");return;}
  setConnecting(true);setWalletError("");
  try{
   const accounts=await provider.request({method:"eth_requestAccounts"});
   updateAccount(accounts);
   const chain=await provider.request({method:"eth_chainId"});
   updateChain(chain);
  }catch(error){
   setWalletError(error instanceof Error?error.message:"Wallet connection was not completed.");
  }finally{setConnecting(false);}
 }
 const network=chainId?({"0x7a69":"Hardhat Local","0x539":"Hardhat Local","0x1":"Ethereum Mainnet","0xaa36a7":"Sepolia Testnet"} as Record<string,string>)[chainId]||"Unknown network":"Not connected";
 return <div className="roadmap-card" id="web3">
  <div className="roadmap-icon"><WalletCards size={18}/></div><span className="soon">WALLET CONNECTION</span>
  <h3>Web3 wallet readiness</h3>
  <p>Connect an injected EIP-1193 wallet and inspect the active account and chain. This panel does not request signatures or send transactions.</p>
  <div className="wallet-details">
   <div><small>ACCOUNT</small><b>{account?account.slice(0,6)+"…"+account.slice(-4):"Not connected"}</b></div>
   <div><small>NETWORK</small><b>{network}</b></div>
  </div>
  <button className="button secondary" type="button" onClick={()=>void connect()} disabled={connecting}>{connecting?<LoaderCircle size={15} className="spin"/>:<WalletCards size={15}/>} {account?"Reconnect wallet":"Connect wallet"}</button>
  {walletError&&<div className="feedback error"><XCircle size={14}/>{walletError}</div>}
  <p className="form-footnote"><LockKeyhole size={13}/>No seed phrase access · No transaction signing · No funds moved</p>
 </div>;
}
