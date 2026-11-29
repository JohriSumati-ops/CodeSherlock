
import React, { useState, useRef } from "react";
import {
  Code2,
  ArrowRight,
  ShieldCheck,
  Bug,
  FlaskConical,
  FileCode2,
  UploadCloud,
  Search,
  LayoutDashboard,
  FolderGit2,
  Settings,
  Activity,
  CheckCircle2,
  Clock3,
  ChevronRight,
  Zap,
  Menu,
  X,
  Sparkles,
  GitBranch,
  Terminal,
  Shield,
} from "lucide-react";

const agents = [
  {
    icon: FolderGit2,
    name: "Repository Analyst",
    desc: "Maps your codebase, files, functions and dependencies.",
    color: "#8b9cff",
  },
  {
    icon: Bug,
    name: "Bug Investigator",
    desc: "Finds suspicious logic, bugs and hidden edge cases.",
    color: "#ff7777",
  },
  {
    icon: FlaskConical,
    name: "Test Engineer",
    desc: "Creates and runs test cases to verify your code.",
    color: "#c18aff",
  },
  {
    icon: ShieldCheck,
    name: "Review Agent",
    desc: "Reviews findings and ranks issues by severity.",
    color: "#52d6a0",
  },
];

const styles = `
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

* { box-sizing: border-box; }
body { margin: 0; background: #080b12; }
button { font: inherit; cursor: pointer; }
.cs-app {
  min-height: 100vh; background: #080b12; color: #f3f5fa;
  font-family: 'DM Sans', sans-serif;
}
.cs-nav {
  height: 76px; display: flex; align-items: center;
  justify-content: space-between; padding: 0 7%;
  border-bottom: 1px solid #202532; background: #0b0f18;
}
.cs-brand { display: flex; align-items: center; gap: 11px; font-family: 'Space Grotesk'; font-size: 22px; font-weight: 700; }
.cs-logo {
  width: 38px; height: 38px; display: grid; place-items: center;
  border-radius: 11px; color: white; background: linear-gradient(135deg,#6678ff,#9b65ef);
}
.cs-navlinks { display: flex; align-items: center; gap: 30px; color: #a4adbd; font-size: 14px; }
.cs-navlinks span { cursor: pointer; }
.cs-navlinks span:hover { color: white; }
.cs-btn {
  border: 0; border-radius: 9px; padding: 12px 19px;
  background: #6678ff; color: white; font-weight: 700;
  display: inline-flex; align-items: center; justify-content: center; gap: 9px;
}
.cs-btn:hover { background: #7d8cff; }
.cs-btn-outline { background: transparent; border: 1px solid #343c50; color: #e4e8f1; }
.cs-btn-outline:hover { background: #171e2c; }
.cs-hero {
  max-width: 1150px; margin: auto; padding: 90px 25px 75px;
  display: grid; grid-template-columns: 1.05fr .95fr; gap: 55px; align-items: center;
}
.cs-eyebrow {
  display: inline-flex; align-items: center; gap: 8px; padding: 8px 13px;
  border: 1px solid #343b58; border-radius: 30px; color: #aeb9ff;
  background: #141a2b; font-size: 12px; font-weight: 700;
}
.cs-hero h1 {
  font-family: 'Space Grotesk'; font-size: clamp(42px,5vw,65px);
  line-height: 1.08; letter-spacing: -2.5px; margin: 25px 0 20px;
}
.cs-gradient { background: linear-gradient(90deg,#8795ff,#c18aff); color: transparent; background-clip: text; }
.cs-subtitle { color: #9ba5b6; font-size: 17px; line-height: 1.8; max-width: 520px; }
.cs-actions { display: flex; gap: 13px; flex-wrap: wrap; margin-top: 30px; }
.cs-note { color: #687386; font-size: 12px; margin-top: 19px; }
.cs-codecard {
  background: #101622; border: 1px solid #283247; border-radius: 16px;
  overflow: hidden; box-shadow: 0 25px 90px #0008;
}
.cs-codehead { padding: 15px 18px; border-bottom: 1px solid #283247; display: flex; justify-content: space-between; color: #a8b2c5; font-size: 12px; }
.cs-dots { display: flex; gap: 6px; }
.cs-dots i { width: 8px; height: 8px; border-radius: 50%; background: #ff7777; }
.cs-dots i:nth-child(2) { background: #f5c56b; }
.cs-dots i:nth-child(3) { background: #56d6a0; }
.cs-code { padding: 23px; font: 13px/2 'Consolas', monospace; color: #aab6ca; }
.cs-code .purple { color: #c39aff; }
.cs-code .blue { color: #8cbaff; }
.cs-code .green { color: #7bd9a8; }
.cs-code .red { color: #ff8888; }
.cs-alert { margin: 0 18px 18px; border: 1px solid #713c48; border-radius: 9px; padding: 12px; color: #ff9b9b; background: #301a25; font-size: 12px; display: flex; gap: 9px; align-items: center; }
.cs-section { padding: 65px 7%; max-width: 1250px; margin: auto; }
.cs-section-title { text-align: center; font-family: 'Space Grotesk'; font-size: 32px; margin: 0 0 12px; }
.cs-section-desc { text-align: center; color: #929caf; margin: 0 auto 35px; max-width: 600px; line-height: 1.7; }
.cs-agentgrid { display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; }
.cs-agent {
  border: 1px solid #252d3c; background: #101621; border-radius: 13px;
  padding: 22px; min-height: 175px;
}
.cs-agenticon { width: 42px; height: 42px; border-radius: 11px; display: grid; place-items: center; background: #20283a; margin-bottom: 18px; }
.cs-agent h3 { font-size: 15px; margin: 0 0 9px; }
.cs-agent p { color: #929caf; font-size: 13px; line-height: 1.6; margin: 0; }
.cs-workflow { display: grid; grid-template-columns: repeat(4,1fr); gap: 18px; }
.cs-step { padding: 20px; border-left: 2px solid #6578ff; background: #101621; border-radius: 0 10px 10px 0; }
.cs-step b { font-size: 14px; }
.cs-step p { color: #929caf; font-size: 13px; line-height: 1.6; }
.cs-footer { border-top: 1px solid #202532; padding: 25px 7%; color: #737f91; font-size: 12px; text-align: center; }
.cs-dashboard { display: flex; min-height: calc(100vh - 76px); }
.cs-sidebar { width: 235px; padding: 25px 16px; border-right: 1px solid #202532; background: #0b0f18; flex-shrink: 0; }
.cs-side-label { color: #687386; font-size: 10px; font-weight: 700; letter-spacing: 1.3px; padding: 15px 12px 9px; }
.cs-sideitem { display: flex; align-items: center; gap: 12px; color: #9ba5b6; padding: 12px; border-radius: 8px; font-size: 13px; margin: 3px 0; cursor: pointer; }
.cs-sideitem.active, .cs-sideitem:hover { color: white; background: #1a2340; }
.cs-main { flex: 1; padding: 35px; min-width: 0; max-width: 1100px; margin: auto; }
.cs-pagehead { display: flex; justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 28px; }
.cs-pagehead h1 { font: 700 27px 'Space Grotesk'; margin: 0 0 7px; }
.cs-muted { color: #8e9aac; font-size: 13px; }
.cs-stats { display: grid; grid-template-columns: repeat(3,1fr); gap: 15px; margin-bottom: 25px; }
.cs-stat { padding: 19px; border: 1px solid #252d3c; background: #101621; border-radius: 12px; }
.cs-stat-label { color: #929caf; font-size: 12px; display: flex; align-items: center; gap: 8px; }
.cs-stat-value { font: 700 27px 'Space Grotesk'; margin-top: 12px; }
.cs-panel { background: #101621; border: 1px solid #252d3c; border-radius: 13px; padding: 23px; margin-bottom: 20px; }
.cs-panel h2 { font: 600 17px 'Space Grotesk'; margin: 0 0 7px; }
.cs-upload {
  border: 1px dashed #465372; border-radius: 12px; padding: 35px 15px;
  text-align: center; background: #111a2a; margin-top: 18px;
}
.cs-uploadicon { color: #91a0ff; margin-bottom: 12px; }
.cs-upload p { color: #929caf; font-size: 13px; }
.cs-agentrow { display: flex; align-items: center; gap: 13px; padding: 14px 0; border-bottom: 1px solid #252d3c; }
.cs-agentrow:last-child { border: 0; }
.cs-agentrow .cs-agenticon { margin: 0; width: 38px; height: 38px; flex-shrink: 0; }
.cs-agentrow strong { font-size: 13px; }
.cs-agentrow small { display: block; color: #8995a8; margin-top: 4px; font-size: 11px; }
.cs-status { margin-left: auto; color: #8995a8; font-size: 11px; }
.cs-mobile { display: none; }
@media(max-width:850px) {
  .cs-hero { grid-template-columns: 1fr; padding-top: 60px; }
  .cs-agentgrid,.cs-workflow { grid-template-columns: repeat(2,1fr); }
  .cs-navlinks { display: none; }
}
@media(max-width:600px) {
  .cs-nav { padding: 0 18px; }
  .cs-hero { padding: 50px 20px; }
  .cs-hero h1 { font-size: 43px; }
  .cs-section { padding: 45px 20px; }
  .cs-agentgrid,.cs-workflow { grid-template-columns: 1fr; }
  .cs-sidebar { display: none; }
  .cs-main { padding: 22px 15px; }
  .cs-stats { grid-template-columns: 1fr; }
  .cs-pagehead { align-items: flex-start; flex-direction: column; }
}
`;

function Brand() {
  return (
    <div className="cs-brand">
      <div className="cs-logo"><Code2 size={22} /></div>
      <span>CodeSherlock</span>
    </div>
  );
}

function Landing({ onOpen }) {
  return (
    <>
      <nav className="cs-nav">
        <Brand />
        <div className="cs-navlinks">
          <span onClick={() => document.getElementById("agents")?.scrollIntoView({ behavior: "smooth" })}>AI Agents</span>
          <span onClick={() => document.getElementById("workflow")?.scrollIntoView({ behavior: "smooth" })}>How it works</span>
          <span>About</span>
        </div>
        <button className="cs-btn" onClick={onOpen}>Open Workspace <ArrowRight size={16} /></button>
      </nav>

      <section className="cs-hero">
        <div>
          <div className="cs-eyebrow"><Sparkles size={14} /> MULTI-AGENT AI CODE REVIEW</div>
          <h1>Find bugs.<br /><span className="cs-gradient">Fix smarter.</span><br />Ship with confidence.</h1>
          <p className="cs-subtitle">
            Meet your AI-powered code review team. Analyze repositories,
            investigate bugs, generate tests and review fixes — all in one workspace.
          </p>
          <div className="cs-actions">
            <button className="cs-btn" onClick={onOpen}>Get Started <ArrowRight size={17} /></button>
            <button className="cs-btn cs-btn-outline" onClick={() => document.getElementById("workflow")?.scrollIntoView({ behavior: "smooth" })}>Explore workflow</button>
          </div>
          <p className="cs-note"><Shield size={13} style={{ verticalAlign: "middle" }} /> Designed for safer, evidence-based code analysis.</p>
        </div>

        <div className="cs-codecard">
          <div className="cs-codehead">
            <span>example.py</span>
            <div className="cs-dots"><i /><i /><i /></div>
          </div>
          <div className="cs-code">
            <div><span className="purple">def</span> <span className="blue">find_max</span>(numbers):</div>
            <div>&nbsp;&nbsp;&nbsp;&nbsp;maximum = numbers[<span className="green">0</span>]</div>
            <div>&nbsp;&nbsp;&nbsp;&nbsp;<span className="purple">for</span> n <span className="purple">in</span> numbers:</div>
            <div>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span className="purple">if</span> n &gt; maximum:</div>
            <div>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;maximum = n</div>
            <div>&nbsp;&nbsp;&nbsp;&nbsp;<span className="purple">return</span> maximum</div>
            <br />
            <div className="green"># AI review in progress...</div>
          </div>
          <div className="cs-alert"><Bug size={17} /> Potential edge case: empty input list is not handled.</div>
        </div>
      </section>

      <section className="cs-section" id="agents">
        <h2 className="cs-section-title">Your AI-powered review team</h2>
        <p className="cs-section-desc">Four specialized agents collaborate to understand, investigate, test and review your code.</p>
        <div className="cs-agentgrid">
          {agents.map((agent) => {
            const Icon = agent.icon;
            return (
              <div className="cs-agent" key={agent.name}>
                <div className="cs-agenticon" style={{ color: agent.color }}><Icon size={22} /></div>
                <h3>{agent.name}</h3>
                <p>{agent.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      <section className="cs-section" id="workflow">
        <h2 className="cs-section-title">From repository to reliable fixes</h2>
        <p className="cs-section-desc">A structured workflow that keeps every step clear and reviewable.</p>
        <div className="cs-workflow">
          {[
            ["01", "Upload repository", "Start by uploading your ZIP repository."],
            ["02", "Analyze code", "Map files, functions and dependencies."],
            ["03", "Investigate & test", "Find bugs and verify them with tests."],
            ["04", "Review the fix", "Understand findings and proposed patches."],
          ].map(([num, title, desc]) => (
            <div className="cs-step" key={num}>
              <div className="cs-gradient">{num}</div>
              <b>{title}</b>
              <p>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="cs-footer">CodeSherlock · Multi-Agent Code Review & Debugging</footer>
    </>
  );
}

function Dashboard({ onHome }) {
  const [file, setFile] = useState(null);
  const fileInput = useRef(null);

  const handleFile = (event) => {
    const selected = event.target.files?.[0];
    if (selected) setFile(selected);
  };

  return (
    <>
      <nav className="cs-nav">
        <Brand />
        <button className="cs-btn cs-btn-outline" onClick={onHome}> <ArrowRight size={15} style={{ transform: "rotate(180deg)" }} /> Back to Home</button>
      </nav>

      <div className="cs-dashboard">
        <aside className="cs-sidebar">
          <div className="cs-side-label">WORKSPACE</div>
          <div className="cs-sideitem active"><LayoutDashboard size={17} /> Overview</div>
          <div className="cs-sideitem"><FolderGit2 size={17} /> Repositories</div>
          <div className="cs-sideitem"><Bug size={17} /> Bug Findings</div>
          <div className="cs-sideitem"><FlaskConical size={17} /> Test Results</div>
          <div className="cs-sideitem"><FileCode2 size={17} /> Patches</div>
          <div className="cs-side-label">PREFERENCES</div>
          <div className="cs-sideitem"><Settings size={17} /> Settings</div>
        </aside>

        <main className="cs-main">
          <div className="cs-pagehead">
            <div>
              <h1>Welcome to your workspace</h1>
              <div className="cs-muted">Analyze your code. Find bugs. Build with confidence.</div>
            </div>
            <div className="cs-eyebrow"><Activity size={14} /> SYSTEM READY</div>
          </div>

          <div className="cs-stats">
            <div className="cs-stat"><div className="cs-stat-label"><FolderGit2 size={15} /> Repositories</div><div className="cs-stat-value">0</div></div>
            <div className="cs-stat"><div className="cs-stat-label"><Bug size={15} /> Bugs detected</div><div className="cs-stat-value">0</div></div>
            <div className="cs-stat"><div className="cs-stat-label"><CheckCircle2 size={15} /> Tests passed</div><div className="cs-stat-value">0</div></div>
          </div>

          <section className="cs-panel">
            <h2>Upload a repository</h2>
            <p className="cs-muted">Upload a ZIP file containing your Python project to begin analysis.</p>
            <div className="cs-upload">
              <UploadCloud size={35} className="cs-uploadicon" />
              <h3>{file ? file.name : "Drop your repository here"}</h3>
              <p>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB · File selected` : "Choose a ZIP file from your computer (maximum 20 MB)."}</p>
              <input ref={fileInput} type="file" accept=".zip,application/zip" hidden onChange={handleFile} />
              <button className="cs-btn" onClick={() => fileInput.current?.click()}>
                <UploadCloud size={16} /> {file ? "Choose another file" : "Browse files"}
              </button>
              {file && <p style={{ color: "#71dca8" }}>File selected successfully. Backend upload connection is not enabled yet.</p>}
            </div>
          </section>

          <section className="cs-panel">
            <h2>Meet your AI agents</h2>
            <p className="cs-muted">Your specialized agents are ready to work together.</p>
            {agents.map((agent) => {
              const Icon = agent.icon;
              return (
                <div className="cs-agentrow" key={agent.name}>
                  <div className="cs-agenticon" style={{ color: agent.color }}><Icon size={20} /></div>
                  <div><strong>{agent.name}</strong><small>{agent.desc}</small></div>
                  <span className="cs-status">Ready</span>
                </div>
              );
            })}
          </section>
        </main>
      </div>
    </>
  );
}

export default function App() {
  const [page, setPage] = useState("landing");

  return (
    <div className="cs-app">
      <style>{styles}</style>
      {page === "landing"
        ? <Landing onOpen={() => setPage("dashboard")} />
        : <Dashboard onHome={() => setPage("landing")} />}
    </div>
  );
}
