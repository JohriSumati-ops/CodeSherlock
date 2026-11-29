
import React, { useRef, useState } from "react";
import {
  Code2,
  ArrowRight,
  ShieldCheck,
  Bug,
  FlaskConical,
  FileCode2,
  UploadCloud,
  LayoutDashboard,
  FolderGit2,
  Settings,
  Activity,
  CheckCircle2,
  Sparkles,
  Shield,
  X,
  LoaderCircle,
  Search,
  Play,
  Wrench,
  ClipboardCheck,
  RefreshCw,
  AlertCircle,
} from "lucide-react";
import { api } from "./api";

/* =========================================================
   AGENTS
========================================================= */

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
    desc: "Discovers and executes tests in an isolated Docker environment.",
    color: "#c18aff",
  },
  {
    icon: ShieldCheck,
    name: "Review Agent",
    desc: "Consolidates findings, tests and patch validation.",
    color: "#52d6a0",
  },
];

const navigation = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "repository", label: "Repository", icon: FolderGit2 },
  { id: "analysis", label: "Code Analysis", icon: Search },
  { id: "bugs", label: "Bug Findings", icon: Bug },
  { id: "tests", label: "Test Results", icon: FlaskConical },
  { id: "patches", label: "Patches", icon: FileCode2 },
  { id: "review", label: "Final Review", icon: ShieldCheck },
];

/* =========================================================
   STYLES
========================================================= */

const styles = `
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

* { box-sizing: border-box; }
body { margin: 0; background: #080b12; }
button, input, select { font: inherit; }
button { cursor: pointer; }

.cs-app {
  min-height: 100vh;
  background: #080b12;
  color: #f3f5fa;
  font-family: 'DM Sans', sans-serif;
}

.cs-nav {
  min-height: 76px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding: 0 5%;
  border-bottom: 1px solid #202532;
  background: #0b0f18;
}

.cs-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  font-family: 'Space Grotesk';
  font-size: 22px;
  font-weight: 700;
}

.cs-logo {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 11px;
  color: white;
  background: linear-gradient(135deg,#6678ff,#9b65ef);
}

.cs-btn {
  border: 0;
  border-radius: 9px;
  padding: 11px 17px;
  background: #6678ff;
  color: white;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  transition: .2s;
}

.cs-btn:hover { background: #7d8cff; }
.cs-btn:disabled { opacity: .45; cursor: not-allowed; }

.cs-btn-outline {
  background: transparent;
  border: 1px solid #343c50;
  color: #e4e8f1;
}

.cs-btn-outline:hover { background: #171e2c; }

.cs-hero {
  max-width: 1150px;
  margin: auto;
  padding: 90px 25px 75px;
  display: grid;
  grid-template-columns: 1.05fr .95fr;
  gap: 55px;
  align-items: center;
}

.cs-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 13px;
  border: 1px solid #343b58;
  border-radius: 30px;
  color: #aeb9ff;
  background: #141a2b;
  font-size: 12px;
  font-weight: 700;
}

.cs-hero h1 {
  font-family: 'Space Grotesk';
  font-size: clamp(42px,5vw,65px);
  line-height: 1.08;
  letter-spacing: -2.5px;
  margin: 25px 0 20px;
}

.cs-gradient {
  background: linear-gradient(90deg,#8795ff,#c18aff);
  color: transparent;
  background-clip: text;
}

.cs-subtitle {
  color: #9ba5b6;
  font-size: 17px;
  line-height: 1.8;
  max-width: 520px;
}

.cs-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 24px;
}

.cs-note {
  color: #687386;
  font-size: 12px;
  margin-top: 19px;
}

.cs-codecard {
  background: #101622;
  border: 1px solid #283247;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 25px 90px #0008;
}

.cs-codehead {
  padding: 15px 18px;
  border-bottom: 1px solid #283247;
  display: flex;
  justify-content: space-between;
  color: #a8b2c5;
  font-size: 12px;
}

.cs-dots { display: flex; gap: 6px; }
.cs-dots i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ff7777;
}
.cs-dots i:nth-child(2) { background: #f5c56b; }
.cs-dots i:nth-child(3) { background: #56d6a0; }

.cs-code {
  padding: 23px;
  font: 13px/2 Consolas, monospace;
  color: #aab6ca;
}
.cs-code .purple { color: #c39aff; }
.cs-code .blue { color: #8cbaff; }
.cs-code .green { color: #7bd9a8; }

.cs-alert {
  margin: 0 18px 18px;
  border: 1px solid #713c48;
  border-radius: 9px;
  padding: 12px;
  color: #ff9b9b;
  background: #301a25;
  font-size: 12px;
  display: flex;
  gap: 9px;
  align-items: center;
}

.cs-section {
  padding: 65px 7%;
  max-width: 1250px;
  margin: auto;
}

.cs-section-title {
  text-align: center;
  font-family: 'Space Grotesk';
  font-size: 32px;
  margin: 0 0 12px;
}

.cs-section-desc {
  text-align: center;
  color: #929caf;
  margin: 0 auto 35px;
  max-width: 600px;
  line-height: 1.7;
}

.cs-agentgrid {
  display: grid;
  grid-template-columns: repeat(4,1fr);
  gap: 16px;
}

.cs-agent {
  border: 1px solid #252d3c;
  background: #101621;
  border-radius: 13px;
  padding: 22px;
  min-height: 175px;
}

.cs-agenticon {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  background: #20283a;
  margin-bottom: 18px;
}

.cs-agent h3 { font-size: 15px; margin: 0 0 9px; }
.cs-agent p {
  color: #929caf;
  font-size: 13px;
  line-height: 1.6;
  margin: 0;
}

.cs-workflow {
  display: grid;
  grid-template-columns: repeat(4,1fr);
  gap: 18px;
}

.cs-step {
  padding: 20px;
  border-left: 2px solid #6578ff;
  background: #101621;
  border-radius: 0 10px 10px 0;
}

.cs-step b { font-size: 14px; }
.cs-step p {
  color: #929caf;
  font-size: 13px;
  line-height: 1.6;
}

.cs-footer {
  border-top: 1px solid #202532;
  padding: 25px 7%;
  color: #737f91;
  font-size: 12px;
  text-align: center;
}

/* DASHBOARD */

.cs-dashboard {
  display: flex;
  min-height: calc(100vh - 76px);
}

.cs-sidebar {
  width: 235px;
  padding: 25px 15px;
  border-right: 1px solid #202532;
  background: #0b0f18;
  flex-shrink: 0;
}

.cs-side-label {
  color: #687386;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.3px;
  padding: 15px 12px 9px;
}

.cs-sideitem {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #9ba5b6;
  padding: 12px;
  border-radius: 8px;
  font-size: 13px;
  margin: 3px 0;
  cursor: pointer;
  transition: .2s;
}

.cs-sideitem:hover { background: #151c2b; color: white; }
.cs-sideitem.active { color: white; background: #1a2340; }

.cs-main {
  flex: 1;
  padding: 35px;
  min-width: 0;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.cs-pagehead {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 28px;
}

.cs-pagehead h1 {
  font: 700 27px 'Space Grotesk';
  margin: 0 0 7px;
}

.cs-muted {
  color: #8e9aac;
  font-size: 13px;
  line-height: 1.6;
}

.cs-stats {
  display: grid;
  grid-template-columns: repeat(4,1fr);
  gap: 15px;
  margin-bottom: 25px;
}

.cs-stat {
  padding: 19px;
  border: 1px solid #252d3c;
  background: #101621;
  border-radius: 12px;
}

.cs-stat-label {
  color: #929caf;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cs-stat-value {
  font: 700 27px 'Space Grotesk';
  margin-top: 12px;
}

.cs-panel {
  background: #101621;
  border: 1px solid #252d3c;
  border-radius: 13px;
  padding: 23px;
  margin-bottom: 20px;
  min-width: 0;
}

.cs-panel h2 {
  font: 600 17px 'Space Grotesk';
  margin: 0 0 7px;
}

.cs-panel h3 {
  font-size: 14px;
  margin: 0 0 8px;
}

.cs-upload {
  border: 1px dashed #465372;
  border-radius: 12px;
  padding: 30px 15px;
  text-align: center;
  background: #111a2a;
  margin-top: 18px;
}

.cs-uploadicon {
  color: #91a0ff;
  margin-bottom: 12px;
}

.cs-upload p {
  color: #929caf;
  font-size: 13px;
}

.cs-agentrow {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 14px 0;
  border-bottom: 1px solid #252d3c;
}

.cs-agentrow:last-child { border: 0; }
.cs-agentrow .cs-agenticon {
  margin: 0;
  width: 38px;
  height: 38px;
  flex-shrink: 0;
}

.cs-agentrow strong { font-size: 13px; }
.cs-agentrow small {
  display: block;
  color: #8995a8;
  margin-top: 4px;
  font-size: 11px;
}

.cs-status {
  margin-left: auto;
  color: #8995a8;
  font-size: 11px;
}

.cs-result, .cs-error, .cs-info {
  margin-top: 16px;
  padding: 14px;
  border-radius: 9px;
  font-size: 13px;
  overflow-wrap: anywhere;
}

.cs-result {
  background: #101f1d;
  border: 1px solid #285744;
  color: #8de0b2;
}

.cs-error {
  background: #301a25;
  border: 1px solid #713c48;
  color: #ff9b9b;
}

.cs-info {
  background: #151e34;
  border: 1px solid #35466c;
  color: #b6c6ff;
}

.cs-filelist {
  margin-top: 12px;
  max-height: 190px;
  overflow: auto;
  color: #aeb9cb;
  font: 12px/1.8 Consolas, monospace;
  text-align: left;
}

.cs-action-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 17px 0;
  border-bottom: 1px solid #252d3c;
}

.cs-action-card:last-child { border-bottom: 0; }

.cs-action-copy {
  display: flex;
  align-items: center;
  gap: 13px;
  min-width: 0;
}

.cs-action-copy strong {
  display: block;
  font-size: 13px;
  margin-bottom: 5px;
}

.cs-action-copy small {
  color: #8995a8;
  font-size: 11px;
  line-height: 1.5;
}

.cs-action-icon {
  width: 39px;
  height: 39px;
  display: grid;
  place-items: center;
  background: #20283a;
  color: #aab6ff;
  border-radius: 10px;
  flex-shrink: 0;
}

.cs-action-card button { flex-shrink: 0; }

.cs-json {
  margin-top: 14px;
  background: #090e18;
  border: 1px solid #273247;
  border-radius: 9px;
  padding: 15px;
  overflow: auto;
  max-height: 420px;
  color: #b7c5dc;
  font: 12px/1.65 Consolas, monospace;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.cs-finding {
  border: 1px solid #30394d;
  border-radius: 10px;
  padding: 15px;
  margin-top: 12px;
  background: #0d1420;
}

.cs-finding-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 9px;
}

.cs-tag {
  display: inline-flex;
  padding: 4px 8px;
  border-radius: 20px;
  background: #252d40;
  color: #b8c5ff;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
}

.cs-tag.high, .cs-tag.critical {
  background: #45232d;
  color: #ff9b9b;
}

.cs-tag.medium {
  background: #453922;
  color: #f5ce82;
}

.cs-tag.low {
  background: #1c3c34;
  color: #8de0b2;
}

.cs-finding p {
  color: #9ba7bb;
  font-size: 12px;
  line-height: 1.6;
  margin: 7px 0;
}

.cs-select {
  width: 100%;
  padding: 11px 12px;
  color: #e4e8f1;
  background: #0b111c;
  border: 1px solid #354057;
  border-radius: 8px;
  margin: 12px 0;
}

.cs-empty {
  text-align: center;
  padding: 35px 15px;
  color: #8793a7;
  font-size: 13px;
}

.cs-empty svg { margin-bottom: 10px; color: #6578ff; }

.cs-divider {
  height: 1px;
  background: #252d3c;
  margin: 18px 0;
}

.cs-inline {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.cs-spinner { animation: cs-spin 1s linear infinite; }
@keyframes cs-spin { to { transform: rotate(360deg); } }

@media(max-width:1000px) {
  .cs-sidebar { width: 195px; }
  .cs-stats { grid-template-columns: repeat(2,1fr); }
}

@media(max-width:850px) {
  .cs-hero { grid-template-columns: 1fr; padding-top: 60px; }
  .cs-agentgrid,.cs-workflow { grid-template-columns: repeat(2,1fr); }
}

@media(max-width:650px) {
  .cs-sidebar { width: 62px; padding: 20px 7px; }
  .cs-side-label { display: none; }
  .cs-sideitem { justify-content: center; font-size: 0; padding: 13px 5px; }
  .cs-sideitem svg { width: 20px; height: 20px; }
  .cs-main { padding: 22px 14px; }
  .cs-stats { grid-template-columns: repeat(2,1fr); }
  .cs-action-card { align-items: flex-start; flex-direction: column; }
  .cs-pagehead { align-items: flex-start; flex-direction: column; }
  .cs-agentgrid,.cs-workflow { grid-template-columns: 1fr; }
  .cs-hero h1 { font-size: 43px; }
  .cs-nav { padding: 12px 18px; }
}
`;

/* =========================================================
   SHARED COMPONENTS
========================================================= */

function Brand() {
  return (
    <div className="cs-brand">
      <div className="cs-logo">
        <Code2 size={22} />
      </div>
      <span>CodeSherlock</span>
    </div>
  );
}

function JsonResult({ title, data }) {
  if (data == null) return null;

  return (
    <section className="cs-panel">
      <h2>{title}</h2>
      <pre className="cs-json">
        {JSON.stringify(data, null, 2)}
      </pre>
    </section>
  );
}

function ActionCard({
  icon: Icon,
  title,
  description,
  buttonText,
  onClick,
  loading,
  disabled,
}) {
  return (
    <div className="cs-action-card">
      <div className="cs-action-copy">
        <div className="cs-action-icon">
          <Icon size={19} />
        </div>
        <div>
          <strong>{title}</strong>
          <small>{description}</small>
        </div>
      </div>

      <button
        className="cs-btn"
        onClick={onClick}
        disabled={disabled || loading}
      >
        {loading ? (
          <>
            <LoaderCircle size={15} className="cs-spinner" />
            Working...
          </>
        ) : (
          <>
            {buttonText}
            <ArrowRight size={15} />
          </>
        )}
      </button>
    </div>
  );
}

/* =========================================================
   LANDING PAGE
========================================================= */

function Landing({ onOpen }) {
  return (
    <>
      <nav className="cs-nav">
        <Brand />

        <button className="cs-btn" onClick={onOpen}>
          Open Workspace <ArrowRight size={16} />
        </button>
      </nav>

      <section className="cs-hero">
        <div>
          <div className="cs-eyebrow">
            <Sparkles size={14} />
            MULTI-AGENT AI CODE REVIEW
          </div>

          <h1>
            Find bugs.
            <br />
            <span className="cs-gradient">Fix smarter.</span>
            <br />
            Ship with confidence.
          </h1>

          <p className="cs-subtitle">
            Meet your AI-powered code review team. Analyze repositories,
            investigate bugs, generate tests and review fixes — all in one
            workspace.
          </p>

          <div className="cs-actions">
            <button className="cs-btn" onClick={onOpen}>
              Get Started <ArrowRight size={17} />
            </button>
          </div>

          <p className="cs-note">
            <Shield size={13} style={{ verticalAlign: "middle" }} />
            {" "}Designed for safer, evidence-based code analysis.
          </p>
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

          <div className="cs-alert">
            <Bug size={17} />
            Potential edge case: empty input list is not handled.
          </div>
        </div>
      </section>

      <section className="cs-section">
        <h2 className="cs-section-title">Your AI-powered review team</h2>
        <p className="cs-section-desc">
          Four specialized agents collaborate to understand, investigate,
          test and review your code.
        </p>

        <div className="cs-agentgrid">
          {agents.map((agent) => {
            const Icon = agent.icon;

            return (
              <div className="cs-agent" key={agent.name}>
                <div
                  className="cs-agenticon"
                  style={{ color: agent.color }}
                >
                  <Icon size={22} />
                </div>
                <h3>{agent.name}</h3>
                <p>{agent.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      <section className="cs-section">
        <h2 className="cs-section-title">
          From repository to reliable fixes
        </h2>

        <p className="cs-section-desc">
          A structured workflow that keeps every step clear and reviewable.
        </p>

        <div className="cs-workflow">
          {[
            ["01", "Upload repository", "Upload your ZIP repository."],
            ["02", "Analyze code", "Map files, functions and dependencies."],
            ["03", "Investigate & test", "Find bugs and verify them with tests."],
            ["04", "Review the fix", "Generate and validate patches."],
          ].map(([num, title, desc]) => (
            <div className="cs-step" key={num}>
              <div className="cs-gradient">{num}</div>
              <b>{title}</b>
              <p>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="cs-footer">
        CodeSherlock · Multi-Agent Code Review & Debugging
      </footer>
    </>
  );
}

/* =========================================================
   DASHBOARD
========================================================= */

function Dashboard({ onHome }) {
  const fileInput = useRef(null);

  const [activeTab, setActiveTab] = useState("overview");
  const [file, setFile] = useState(null);
  const [repository, setRepository] = useState(null);

  const [analysis, setAnalysis] = useState(null);
  const [bugReport, setBugReport] = useState(null);
  const [testReport, setTestReport] = useState(null);
  const [testResults, setTestResults] = useState(null);

  const [patch, setPatch] = useState(null);
  const [patchApplication, setPatchApplication] = useState(null);
  const [patchValidation, setPatchValidation] = useState(null);
  const [review, setReview] = useState(null);

  const [selectedFinding, setSelectedFinding] = useState("0");
  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  // Backend upload response contains repository_id and files (array of strings).
  const repositoryId = repository?.repository_id ?? null;

  // FIX: Define uploadedFiles in Dashboard scope so renderRepository can use it.
  const uploadedFiles = Array.isArray(repository?.files)
    ? repository.files
    : [];

  const findings = Array.isArray(bugReport?.findings)
    ? bugReport.findings
    : [];

  const completedSteps = [
    repository,
    analysis,
    bugReport,
    testReport,
    testResults,
    patch,
    patchApplication,
    patchValidation,
    review,
  ].filter(Boolean).length;

  const runAction = async (actionName, action, onSuccess, successMessage) => {
    setLoading(actionName);
    setError("");
    setNotice("");

    try {
      const result = await action();
      onSuccess?.(result);
      setNotice(successMessage || "Operation completed successfully.");
      return result;
    } catch (err) {
      setError(err?.message || "Something went wrong. Check the backend logs.");
      return null;
    } finally {
      setLoading("");
    }
  };

  const handleFile = (event) => {
    const selected = event.target.files?.[0];

    setError("");
    setNotice("");

    if (!selected) {
      setFile(null);
      return;
    }

    if (!selected.name.toLowerCase().endsWith(".zip")) {
      setFile(null);
      setError("Please select a ZIP file.");
      event.target.value = "";
      return;
    }

    setFile(selected);
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Choose a ZIP repository before uploading.");
      return;
    }

    await runAction(
      "upload",
      () => api.uploadRepository(file),
      (result) => {
        if (!result || typeof result !== "object" || !result.repository_id) {
          throw new Error("The server response did not contain a repository ID.");
        }

        setRepository(result);

        setAnalysis(null);
        setBugReport(null);
        setTestReport(null);
        setTestResults(null);
        setPatch(null);
        setPatchApplication(null);
        setPatchValidation(null);
        setReview(null);

        setSelectedFinding("0");
        setActiveTab("repository");
      },
      "Repository uploaded successfully."
    );
  };

  const handleAnalysis = async () => {
    if (!repositoryId) return;

    await runAction(
      "analysis",
      () => api.analyzeRepository(repositoryId),
      (result) => {
        setAnalysis(result);
        setBugReport(null);
        setTestReport(null);
        setTestResults(null);
        setPatch(null);
        setPatchApplication(null);
        setPatchValidation(null);
        setReview(null);
      },
      "Repository analysis completed."
    );
  };

  const handleInvestigation = async () => {
    if (!repositoryId) return;

    await runAction(
      "investigation",
      () => api.investigateBugs(repositoryId),
      (result) => {
        setBugReport(result);
        setPatch(null);
        setPatchApplication(null);
        setPatchValidation(null);
        setReview(null);
      },
      "Bug investigation completed."
    );
  };

  const handleTestDiscovery = async () => {
    if (!repositoryId) return;

    await runAction(
      "discovery",
      () => api.discoverTests(repositoryId),
      (result) => {
        setTestReport(result);
        setTestResults(null);
        setReview(null);
      },
      "Test discovery completed."
    );
  };

  const handleRunTests = async () => {
    if (!repositoryId) return;

    await runAction(
      "tests",
      () => api.runTests(repositoryId),
      (result) => {
        setTestResults(result);
        setReview(null);
      },
      "Original repository tests executed."
    );
  };

  const handleGeneratePatch = async () => {
    if (!repositoryId || !findings.length) return;

    const index = Number(selectedFinding);

    await runAction(
      "generatePatch",
      () => api.generatePatch(repositoryId, index),
      (result) => {
        setPatch(result);
        setPatchApplication(null);
        setPatchValidation(null);
        setReview(null);
      },
      "Patch proposal generated."
    );
  };

  const handleApplyPatch = async () => {
    if (!repositoryId || !patch?.patch_id) return;

    await runAction(
      "applyPatch",
      () => api.applyPatch(repositoryId, patch.patch_id),
      (result) => {
        setPatchApplication(result);
        setPatchValidation(null);
        setReview(null);
      },
      "Patch application completed."
    );
  };

  const handleValidatePatch = async () => {
    if (!repositoryId || !patch?.patch_id) return;

    await runAction(
      "validatePatch",
      () => api.validatePatch(repositoryId, patch.patch_id),
      (result) => {
        setPatchValidation(result);
        setReview(null);
      },
      "Patch validation completed."
    );
  };

  const handleReview = async () => {
    if (!repositoryId) return;

    await runAction(
      "review",
      () => api.generateReview(
        repositoryId,
        patch?.patch_id || undefined
      ),
      setReview,
      "Final review generated."
    );
  };

  const clearRepository = () => {
    setFile(null);
    setRepository(null);
    setAnalysis(null);
    setBugReport(null);
    setTestReport(null);
    setTestResults(null);
    setPatch(null);
    setPatchApplication(null);
    setPatchValidation(null);
    setReview(null);
    setSelectedFinding("0");
    setError("");
    setNotice("");
    setActiveTab("repository");

    if (fileInput.current) {
      fileInput.current.value = "";
    }
  };

  const currentPage = navigation.find((item) => item.id === activeTab);

  const renderFindings = () => {
    if (!findings.length) {
      return (
        <div className="cs-empty">
          <Bug size={30} />
          <p>No findings available. Run Bug Investigator first.</p>
        </div>
      );
    }

    return findings.map((finding, index) => {
      const severity = String(
        finding.severity || finding.priority || "unknown"
      ).toLowerCase();

      return (
        <div className="cs-finding" key={index}>
          <div className="cs-finding-head">
            <strong>
              {finding.title || finding.name || `Finding ${index + 1}`}
            </strong>
            <span className={`cs-tag ${severity}`}>
              {severity}
            </span>
          </div>

          {finding.file && (
            <p><strong>File:</strong> {finding.file}</p>
          )}

          {finding.line && (
            <p><strong>Line:</strong> {finding.line}</p>
          )}

          {finding.description && (
            <p>{finding.description}</p>
          )}

          {finding.message && (
            <p>{finding.message}</p>
          )}

          {finding.recommendation && (
            <p>
              <strong>Recommendation:</strong> {finding.recommendation}
            </p>
          )}

          <div className="cs-muted">Finding index: {index}</div>
        </div>
      );
    });
  };

  const renderOverview = () => (
    <>
      <div className="cs-stats">
        <div className="cs-stat">
          <div className="cs-stat-label">
            <FolderGit2 size={15} /> Repositories
          </div>
          <div className="cs-stat-value">{repository ? 1 : 0}</div>
        </div>

        <div className="cs-stat">
          <div className="cs-stat-label">
            <Bug size={15} /> Bugs detected
          </div>
          <div className="cs-stat-value">
            {bugReport?.total_findings ?? findings.length}
          </div>
        </div>

        <div className="cs-stat">
          <div className="cs-stat-label">
            <FlaskConical size={15} /> Tests discovered
          </div>
          <div className="cs-stat-value">
            {testReport?.total_test_cases ?? "—"}
          </div>
        </div>

        <div className="cs-stat">
          <div className="cs-stat-label">
            <CheckCircle2 size={15} /> Workflow steps
          </div>
          <div className="cs-stat-value">{completedSteps}/9</div>
        </div>
      </div>

      <section className="cs-panel">
        <h2>Workflow progress</h2>
        <p className="cs-muted">
          Run each stage in order to analyze your repository and review fixes.
        </p>

        {[
          ["Repository uploaded", repository],
          ["Repository analyzed", analysis],
          ["Bugs investigated", bugReport],
          ["Tests discovered", testReport],
          ["Original tests executed", testResults],
          ["Patch generated", patch],
          ["Patch applied", patchApplication],
          ["Patch validated", patchValidation],
          ["Final review generated", review],
        ].map(([label, done], index) => (
          <div className="cs-agentrow" key={label}>
            <div className="cs-action-icon">
              {done
                ? <CheckCircle2 size={19} />
                : <span>{index + 1}</span>}
            </div>

            <div>
              <strong>{label}</strong>
              <small>{done ? "Completed" : "Waiting for this stage"}</small>
            </div>

            <span className="cs-status">
              {done ? "Complete" : "Pending"}
            </span>
          </div>
        ))}
      </section>

      <section className="cs-panel">
        <h2>Quick actions</h2>
        <p className="cs-muted">
          Continue with the next available stage of your workflow.
        </p>

        <ActionCard
          icon={FolderGit2}
          title="Upload repository"
          description="Select a ZIP archive containing your Python project."
          buttonText="Open"
          onClick={() => setActiveTab("repository")}
          disabled={!!repository}
        />

        <ActionCard
          icon={Search}
          title="Analyze repository"
          description="Inspect files, functions, classes, imports and syntax errors."
          buttonText="Analyze"
          onClick={handleAnalysis}
          loading={loading === "analysis"}
          disabled={!repositoryId || !!analysis}
        />

        <ActionCard
          icon={Bug}
          title="Investigate bugs"
          description="Run the Bug Investigator on the uploaded repository."
          buttonText="Investigate"
          onClick={handleInvestigation}
          loading={loading === "investigation"}
          disabled={!analysis || !!bugReport}
        />

        <ActionCard
          icon={ShieldCheck}
          title="Generate final review"
          description="Create a consolidated report from the completed workflow."
          buttonText="Review"
          onClick={handleReview}
          loading={loading === "review"}
          disabled={!analysis || !bugReport || !testReport || !!review}
        />
      </section>
    </>
  );

  const renderRepository = () => (
    <>
      <section className="cs-panel">
        <h2>Upload a repository</h2>
        <p className="cs-muted">
          Upload a ZIP file containing your Python project to begin analysis.
          The backend extracts the archive and registers the repository.
        </p>

        <div className="cs-upload">
          <UploadCloud size={35} className="cs-uploadicon" />

          <h3>{file ? file.name : "Choose your repository"}</h3>

          <p>
            {file
              ? `${(file.size / 1024 / 1024).toFixed(2)} MB · ZIP selected`
              : "Select a ZIP file from your computer."}
          </p>

          <input
            ref={fileInput}
            type="file"
            accept=".zip,application/zip"
            hidden
            onChange={handleFile}
          />

          <div className="cs-actions" style={{ justifyContent: "center" }}>
            <button
              className="cs-btn cs-btn-outline"
              onClick={() => fileInput.current?.click()}
              disabled={!!loading}
            >
              <UploadCloud size={16} /> Browse files
            </button>

            <button
              className="cs-btn"
              onClick={handleUpload}
              disabled={!file || !!loading}
            >
              {loading === "upload" ? (
                <>
                  <LoaderCircle size={16} className="cs-spinner" />
                  Uploading...
                </>
              ) : (
                <>
                  Upload repository <ArrowRight size={16} />
                </>
              )}
            </button>
          </div>

          {file && (
            <button
              className="cs-btn cs-btn-outline"
              style={{ marginTop: 12, padding: "7px 12px", fontSize: 12 }}
              onClick={() => {
                setFile(null);
                setError("");
                if (fileInput.current) fileInput.current.value = "";
              }}
            >
              <X size={14} /> Clear selection
            </button>
          )}
        </div>
      </section>

      {repository && (
        <section className="cs-panel">
          <div className="cs-inline">
            <h2>Repository details</h2>
            <span className="cs-tag low">Uploaded</span>
          </div>

          <div className="cs-result">
            <strong>
              <CheckCircle2 size={16} /> Repository uploaded successfully
            </strong>

            <p>
              <strong>Name:</strong>{" "}
              {repository.repository_name || "Uploaded repository"}
            </p>

            <p>
              <strong>Repository ID:</strong> {repositoryId || "Not returned"}
            </p>

            <p>
              <strong>Total Python files:</strong>{" "}
              {repository.total_files ?? uploadedFiles.length}
            </p>

            <p>
              <strong>Status:</strong> {repository.status || "uploaded"}
            </p>

            <div className="cs-filelist">
              {uploadedFiles.length ? (
                uploadedFiles.map((item, index) => (
                  <div key={`${typeof item === "string" ? item : item?.path || item?.name || index}-${index}`}>
                    {typeof item === "string"
                      ? item
                      : item?.path || item?.name || JSON.stringify(item)}
                  </div>
                ))
              ) : (
                <div>No file list returned by the server.</div>
              )}
            </div>
          </div>

          <div className="cs-actions">
            <button
              className="cs-btn cs-btn-outline"
              onClick={clearRepository}
            >
              <RefreshCw size={15} /> Reset workspace
            </button>

            <button
              className="cs-btn"
              onClick={() => setActiveTab("analysis")}
              disabled={!repositoryId}
            >
              Continue to analysis <ArrowRight size={15} />
            </button>
          </div>
        </section>
      )}

      {!repository && (
        <div className="cs-info">
          <AlertCircle size={16} /> No repository has been uploaded in this
          workspace yet.
        </div>
      )}
    </>
  );

  const renderAnalysis = () => (
    <>
      <section className="cs-panel">
        <h2>Repository Analyst</h2>
        <p className="cs-muted">
          Analyze the uploaded repository and map its structure.
        </p>

        <ActionCard
          icon={Search}
          title="Run repository analysis"
          description="Analyzes Python files, functions, classes, imports and syntax errors."
          buttonText={analysis ? "Run again" : "Start analysis"}
          onClick={handleAnalysis}
          loading={loading === "analysis"}
          disabled={!repositoryId}
        />

        {!repositoryId && (
          <div className="cs-info">
            Upload a repository before running analysis.
          </div>
        )}
      </section>

      {analysis && (
        <JsonResult title="Repository analysis results" data={analysis} />
      )}
    </>
  );

  const renderBugs = () => (
    <>
      <section className="cs-panel">
        <h2>Bug Investigator</h2>
        <p className="cs-muted">
          Find suspicious logic, potential bugs and hidden edge cases.
        </p>

        <ActionCard
          icon={Bug}
          title="Run bug investigation"
          description="Requires Repository Analyst to finish first."
          buttonText={bugReport ? "Run again" : "Investigate"}
          onClick={handleInvestigation}
          loading={loading === "investigation"}
          disabled={!analysis}
        />
      </section>

      {bugReport && (
        <section className="cs-panel">
          <h2>Bug findings</h2>

          <div className="cs-stats">
            <div className="cs-stat">
              <div className="cs-stat-label">Total findings</div>
              <div className="cs-stat-value">
                {bugReport.total_findings ?? findings.length}
              </div>
            </div>

            {Object.entries(bugReport.severity_counts || {}).map(
              ([severity, count]) => (
                <div className="cs-stat" key={severity}>
                  <div className="cs-stat-label">{severity}</div>
                  <div className="cs-stat-value">{count}</div>
                </div>
              )
            )}
          </div>

          {renderFindings()}
        </section>
      )}

      {bugReport && (
        <JsonResult title="Complete bug report" data={bugReport} />
      )}
    </>
  );

  const renderTests = () => (
    <>
      <section className="cs-panel">
        <h2>Test Engineer</h2>
        <p className="cs-muted">
          Discover existing tests and execute them in the isolated Docker
          test runner.
        </p>

        <ActionCard
          icon={Search}
          title="Discover tests"
          description="Find test files, test cases and syntax errors."
          buttonText={testReport ? "Discover again" : "Discover tests"}
          onClick={handleTestDiscovery}
          loading={loading === "discovery"}
          disabled={!analysis}
        />

        <ActionCard
          icon={Play}
          title="Run original tests"
          description="Execute the discovered tests inside Docker."
          buttonText={testResults ? "Run again" : "Run tests"}
          onClick={handleRunTests}
          loading={loading === "tests"}
          disabled={!testReport}
        />
      </section>

      {testReport && (
        <JsonResult title="Test discovery report" data={testReport} />
      )}

      {testResults && (
        <section className="cs-panel">
          <h2>Test execution results</h2>

          <div className="cs-result">
            <strong>
              Execution status: {testResults.status || "Completed"}
            </strong>

            {testResults.exit_code != null && (
              <p>Exit code: {testResults.exit_code}</p>
            )}
          </div>

          <JsonResult
            title="Full test execution output"
            data={testResults}
          />
        </section>
      )}
    </>
  );

  const renderPatches = () => (
    <>
      <section className="cs-panel">
        <h2>Patch Generator</h2>
        <p className="cs-muted">
          Select a bug finding and generate a proposed code fix.
        </p>

        {findings.length > 0 ? (
          <>
            <label className="cs-muted" htmlFor="finding-select">
              Select a finding
            </label>

            <select
              id="finding-select"
              className="cs-select"
              value={selectedFinding}
              onChange={(event) => setSelectedFinding(event.target.value)}
            >
              {findings.map((finding, index) => (
                <option value={index} key={index}>
                  {index + 1}. {finding.title || finding.name || `Finding ${index + 1}`}
                  {" — "}
                  {finding.severity || "Unknown severity"}
                </option>
              ))}
            </select>

            <button
              className="cs-btn"
              onClick={handleGeneratePatch}
              disabled={!!loading}
            >
              {loading === "generatePatch" ? (
                <>
                  <LoaderCircle size={16} className="cs-spinner" />
                  Generating...
                </>
              ) : (
                <>
                  <Sparkles size={16} /> Generate patch
                </>
              )}
            </button>
          </>
        ) : (
          <div className="cs-info">
            Run Bug Investigator first. Patch generation requires at least
            one finding.
          </div>
        )}
      </section>

      {patch && (
        <section className="cs-panel">
          <h2>Generated patch</h2>

          <div className="cs-result">
            <strong>Patch status: {patch.status || "Generated"}</strong>
            {patch.patch_id && <p>Patch ID: {patch.patch_id}</p>}
          </div>

          <JsonResult title="Patch proposal details" data={patch} />

          <div className="cs-divider" />

          <ActionCard
            icon={Wrench}
            title="Apply patch"
            description="Apply the generated patch to a separate patched repository. The original repository remains unchanged."
            buttonText="Apply patch"
            onClick={handleApplyPatch}
            loading={loading === "applyPatch"}
            disabled={
              !patch.patch_id ||
              patch.status !== "proposed" ||
              !!patchApplication
            }
          />

          {patchApplication && (
            <div className="cs-result">
              <strong>
                Patch application: {patchApplication.status || "Completed"}
              </strong>
              <JsonResult
                title="Application result"
                data={patchApplication}
              />
            </div>
          )}

          <ActionCard
            icon={ClipboardCheck}
            title="Validate patched repository"
            description="Run Docker tests against the patched repository."
            buttonText="Validate patch"
            onClick={handleValidatePatch}
            loading={loading === "validatePatch"}
            disabled={
              !patchApplication ||
              patchApplication.status !== "applied" ||
              !!patchValidation
            }
          />

          {patchValidation && (
            <JsonResult
              title="Patch validation results"
              data={patchValidation}
            />
          )}
        </section>
      )}

      {!patch && (
        <div className="cs-empty">
          <FileCode2 size={30} />
          <p>No patch has been generated yet.</p>
        </div>
      )}
    </>
  );

  const renderReview = () => (
    <>
      <section className="cs-panel">
        <h2>Final Review Agent</h2>
        <p className="cs-muted">
          Generate a consolidated report using repository analysis, bug
          findings, test discovery, original test execution and optional
          patch results.
        </p>

        <div className="cs-info">
          The backend requires repository analysis, bug investigation and
          test discovery before generating the final review.
        </div>

        <ActionCard
          icon={ShieldCheck}
          title="Generate final review"
          description={
            patch?.patch_id
              ? "The selected patch will also be included in the review."
              : "Generate a review without a patch."
          }
          buttonText={review ? "Generate again" : "Generate review"}
          onClick={handleReview}
          loading={loading === "review"}
          disabled={!analysis || !bugReport || !testReport}
        />
      </section>

      {review && (
        <>
          <section className="cs-panel">
            <h2>Review summary</h2>

            <div className="cs-result">
              <strong>
                Verdict: {review.verdict || "Review completed"}
              </strong>

              {review.review_id && (
                <p>Review ID: {review.review_id}</p>
              )}
            </div>
          </section>

          <JsonResult title="Complete final review" data={review} />
        </>
      )}
    </>
  );

  const renderActivePage = () => {
    switch (activeTab) {
      case "repository":
        return renderRepository();
      case "analysis":
        return renderAnalysis();
      case "bugs":
        return renderBugs();
      case "tests":
        return renderTests();
      case "patches":
        return renderPatches();
      case "review":
        return renderReview();
      default:
        return renderOverview();
    }
  };

  return (
    <>
      <nav className="cs-nav">
        <Brand />

        <div className="cs-inline">
          <span className="cs-eyebrow">
            <Activity size={14} />
            {repository ? "REPOSITORY READY" : "SYSTEM READY"}
          </span>

          <button className="cs-btn cs-btn-outline" onClick={onHome}>
            <ArrowRight
              size={15}
              style={{ transform: "rotate(180deg)" }}
            />
            Home
          </button>
        </div>
      </nav>

      <div className="cs-dashboard">
        <aside className="cs-sidebar">
          <div className="cs-side-label">WORKSPACE</div>

          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <div
                key={item.id}
                className={`cs-sideitem ${
                  activeTab === item.id ? "active" : ""
                }`}
                onClick={() => {
                  setActiveTab(item.id);
                  setError("");
                  setNotice("");
                }}
                title={item.label}
              >
                <Icon size={17} />
                {item.label}
              </div>
            );
          })}

          <div className="cs-side-label">PREFERENCES</div>

          <div
            className="cs-sideitem"
            onClick={() => {
              setActiveTab("overview");
              setNotice("");
              setError("");
            }}
          >
            <Settings size={17} />
            Settings
          </div>
        </aside>

        <main className="cs-main">
          <div className="cs-pagehead">
            <div>
              <h1>
                {activeTab === "overview"
                  ? "Welcome to your workspace"
                  : currentPage?.label}
              </h1>

              <div className="cs-muted">
                {repository
                  ? `Working with ${repository.repository_name || "your repository"}`
                  : "Analyze your code. Find bugs. Build with confidence."}
              </div>
            </div>

            <span className="cs-eyebrow">
              <Activity size={14} />
              {repository ? "REPOSITORY LOADED" : "AWAITING REPOSITORY"}
            </span>
          </div>

          {error && (
            <div className="cs-error">
              <AlertCircle size={16} />
              {" "}{error}
            </div>
          )}

          {notice && (
            <div className="cs-result">
              <CheckCircle2 size={16} />
              {" "}{notice}
            </div>
          )}

          {renderActivePage()}

          <footer className="cs-footer">
            CodeSherlock · Multi-Agent Code Review & Debugging
          </footer>
        </main>
      </div>
    </>
  );
}

/* =========================================================
   APP
========================================================= */

export default function App() {
  const [page, setPage] = useState("landing");

  return (
    <div className="cs-app">
      <style>{styles}</style>

      {page === "landing" ? (
        <Landing onOpen={() => setPage("dashboard")} />
      ) : (
        <Dashboard onHome={() => setPage("landing")} />
      )}
    </div>
  );
}
