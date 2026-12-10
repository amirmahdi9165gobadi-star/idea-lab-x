import React, { useState } from 'react';
import {
  FileText,
  Search,
  Share2,
  GitBranch,
  Bot,
  BookOpen,
  Download,
  CheckCircle2,
  XCircle,
} from 'lucide-react';

type TabKey = 'rag' | 'graph' | 'hypotheses' | 'notes' | 'agents' | 'export';

export default function App() {
  const [activeTab, setActiveTab] = useState<TabKey>('rag');
  const [projectId] = useState('demo-project-1');

  // RAG state
  const [query, setQuery] = useState('');
  const [ragAnswer, setRagAnswer] = useState<string | null>(null);
  const [citations, setCitations] = useState<any[]>([]);

  // Multi-agent state
  const [goal, setGoal] = useState('');
  const [workflow, setWorkflow] = useState<any | null>(null);

  // Notes state
  const [noteTitle, setNoteTitle] = useState('Research Synthesis');
  const [noteContent, setNoteContent] = useState('Initial findings from hybrid RAG.');
  const [notes, setNotes] = useState<any[]>([]);

  const runRagQuery = async () => {
    const res = await fetch('/api/v1/rag/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project_id: projectId, query, top_k: 5, use_hybrid: true }),
    });
    const data = await res.json();
    setRagAnswer(data.answer);
    setCitations(data.citations || []);
  };

  const startWorkflow = async () => {
    const res = await fetch(
      `/api/v1/agents/workflow/start?project_id=${projectId}&goal=${encodeURIComponent(goal)}`,
      { method: 'POST' }
    );
    setWorkflow(await res.json());
  };

  const decideWorkflow = async (approved: boolean) => {
    if (!workflow) return;
    const res = await fetch(
      `/api/v1/agents/workflow/${workflow.run_id}/approve?approved=${approved}`,
      { method: 'POST' }
    );
    setWorkflow(await res.json());
  };

  const saveNote = async () => {
    const res = await fetch(
      `/api/v1/export/notes?project_id=${projectId}&title=${encodeURIComponent(noteTitle)}&content=${encodeURIComponent(noteContent)}`,
      { method: 'POST' }
    );
    const saved = await res.json();
    setNotes((prev) => [saved, ...prev.filter((n) => n.id !== saved.id)]);
  };

  const tabs: { key: TabKey; label: string; icon: React.ReactNode }[] = [
    { key: 'rag', label: 'Hybrid RAG', icon: <Search className="w-4 h-4" /> },
    { key: 'graph', label: 'Knowledge Graph', icon: <Share2 className="w-4 h-4" /> },
    { key: 'hypotheses', label: 'Hypotheses & Compare', icon: <GitBranch className="w-4 h-4" /> },
    { key: 'notes', label: 'Notes & History', icon: <BookOpen className="w-4 h-4" /> },
    { key: 'agents', label: 'Multi-Agent', icon: <Bot className="w-4 h-4" /> },
    { key: 'export', label: 'Export MD/PDF', icon: <Download className="w-4 h-4" /> },
  ];

  return (
    <div style={{ fontFamily: 'Inter, system-ui, sans-serif', minHeight: '100vh', background: '#0f172a', color: '#f8fafc', padding: 24 }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24, borderBottom: '1px solid #334155', paddingBottom: 16 }}>
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 700, margin: 0 }}>IDEA LAB X</h1>
          <p style={{ color: '#94a3b8', margin: '4px 0 0' }}>AI Research, Hybrid RAG, Knowledge Graph &amp; Multi-Agent Innovation Workbench</p>
        </div>
        <span style={{ background: '#1e293b', padding: '6px 12px', borderRadius: 8, fontSize: 13 }}>Project: {projectId}</span>
      </header>

      <nav style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 24 }}>
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setActiveTab(t.key)}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              padding: '8px 14px',
              borderRadius: 8,
              border: 'none',
              cursor: 'pointer',
              background: activeTab === t.key ? '#3b82f6' : '#1e293b',
              color: '#f8fafc',
              fontWeight: 600,
            }}
          >
            {t.icon}
            {t.label}
          </button>
        ))}
      </nav>

      <main style={{ background: '#1e293b', padding: 20, borderRadius: 12 }}>
        {activeTab === 'rag' && (
          <div>
            <h2>Hybrid RAG Search (pgvector + Full-Text Search)</h2>
            <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask a research question across indexed PDFs..."
                style={{ flex: 1, padding: 10, borderRadius: 8, border: '1px solid #334155', background: '#0f172a', color: '#fff' }}
              />
              <button onClick={runRagQuery} style={{ padding: '10px 18px', borderRadius: 8, background: '#3b82f6', color: '#fff', border: 'none', cursor: 'pointer' }}>
                Search
              </button>
            </div>
            {ragAnswer && (
              <div style={{ marginTop: 16, padding: 14, background: '#0f172a', borderRadius: 8 }}>
                <strong>Answer:</strong>
                <p>{ragAnswer}</p>
                <h4>Citations ({citations.length})</h4>
                <ul>
                  {citations.map((c, idx) => (
                    <li key={idx}>
                      <FileText className="w-3 h-3 inline mr-1" /> {c.document_title} (p.{c.page_number}, score {c.score}): {c.snippet}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {activeTab === 'agents' && (
          <div>
            <h2>Multi-Agent Workflow (Human-in-the-Loop)</h2>
            <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
              <input
                value={goal}
                onChange={(e) => setGoal(e.target.value)}
                placeholder="Enter research goal for Researcher, Critic & Planner agents..."
                style={{ flex: 1, padding: 10, borderRadius: 8, border: '1px solid #334155', background: '#0f172a', color: '#fff' }}
              />
              <button onClick={startWorkflow} style={{ padding: '10px 18px', borderRadius: 8, background: '#8b5cf6', color: '#fff', border: 'none', cursor: 'pointer' }}>
                Run Agents
              </button>
            </div>
            {workflow && (
              <div style={{ marginTop: 16, padding: 14, background: '#0f172a', borderRadius: 8 }}>
                <p>Status: <strong>{workflow.status}</strong></p>
                {workflow.steps?.map((s: any, i: number) => (
                  <div key={i} style={{ marginBottom: 8 }}>
                    <strong>{s.agent}:</strong> {s.output || s.feedback || String(s.approved)}
                  </div>
                ))}
                {workflow.status === 'awaiting_human_approval' && (
                  <div style={{ display: 'flex', gap: 10, marginTop: 12 }}>
                    <button onClick={() => decideWorkflow(true)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '8px 14px', background: '#10b981', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer' }}>
                      <CheckCircle2 className="w-4 h-4" /> Approve
                    </button>
                    <button onClick={() => decideWorkflow(false)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '8px 14px', background: '#ef4444', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer' }}>
                      <XCircle className="w-4 h-4" /> Reject
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {activeTab === 'notes' && (
          <div>
            <h2>Research Notes &amp; Version History</h2>
            <input
              value={noteTitle}
              onChange={(e) => setNoteTitle(e.target.value)}
              style={{ width: '100%', padding: 8, marginBottom: 8, borderRadius: 8, border: '1px solid #334155', background: '#0f172a', color: '#fff' }}
            />
            <textarea
              value={noteContent}
              onChange={(e) => setNoteContent(e.target.value)}
              rows={4}
              style={{ width: '100%', padding: 8, marginBottom: 8, borderRadius: 8, border: '1px solid #334155', background: '#0f172a', color: '#fff' }}
            />
            <button onClick={saveNote} style={{ padding: '8px 16px', background: '#3b82f6', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer' }}>
              Save New Version
            </button>
            <div style={{ marginTop: 16 }}>
              {notes.map((n) => (
                <div key={n.id} style={{ padding: 10, background: '#0f172a', borderRadius: 8, marginBottom: 8 }}>
                  <strong>{n.title}</strong> ({n.versions?.length} versions)
                </div>
              ))}
            </div>
          </div>
        )}

        {(activeTab === 'graph' || activeTab === 'hypotheses') && (
          <div>
            <h2>{activeTab === 'graph' ? 'Knowledge Graph Explorer' : 'Hypotheses & Solution Comparison'}</h2>
            <p style={{ color: '#94a3b8' }}>
              Connected to <code>/api/v1/{activeTab === 'graph' ? 'graph' : 'agents/hypotheses'}</code> endpoints.
            </p>
          </div>
        )}

        {activeTab === 'export' && (
          <div>
            <h2>Export Project Report</h2>
            <div style={{ display: 'flex', gap: 12, marginTop: 12 }}>
              <a href={`/api/v1/export/markdown/${projectId}`} style={{ padding: '10px 16px', background: '#3b82f6', color: '#fff', borderRadius: 8, textDecoration: 'none' }}>
                Download Markdown (.md)
              </a>
              <a href={`/api/v1/export/pdf/${projectId}`} style={{ padding: '10px 16px', background: '#10b981', color: '#fff', borderRadius: 8, textDecoration: 'none' }}>
                Download PDF (.pdf)
              </a>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
