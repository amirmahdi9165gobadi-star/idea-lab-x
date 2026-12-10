import React, { useState, useEffect } from "react";

export interface ByokConfig {
  apiKey: string;
  model: string;
  baseUrl: string;
  backendUrl: string;
}

const STORAGE_KEY = "idea_lab_x_byok_config";

const DEFAULT_CONFIG: ByokConfig = {
  apiKey: "",
  model: "gpt-4o-mini",
  baseUrl: "https://api.openai.com/v1",
  backendUrl: "http://localhost:8000",
};

export function getByokConfig(): ByokConfig {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_CONFIG;
    return { ...DEFAULT_CONFIG, ...JSON.parse(raw) };
  } catch {
    return DEFAULT_CONFIG;
  }
}

export function getByokHeaders(): Record<string, string> {
  const cfg = getByokConfig();
  return {
    "Content-Type": "application/json",
    "X-API-Key": cfg.apiKey,
    "X-Model": cfg.model,
    "X-Base-URL": cfg.baseUrl,
  };
}

export async function byokFetch(path: string, options: RequestInit = {}): Promise<Response> {
  const cfg = getByokConfig();
  const base = cfg.backendUrl.replace(/\/+$/, "");
  const url = path.startsWith("http") ? path : `${base}${path.startsWith("/") ? "" : "/"}${path}`;
  return fetch(url, {
    ...options,
    headers: {
      ...getByokHeaders(),
      ...(options.headers || {}),
    },
  });
}

export const ApiKeySettings: React.FC<{ onSave?: (cfg: ByokConfig) => void }> = ({ onSave }) => {
  const [config, setConfig] = useState<ByokConfig>(DEFAULT_CONFIG);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    setConfig(getByokConfig());
  }, []);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
    onSave?.(config);
  };

  const handleClear = () => {
    localStorage.removeItem(STORAGE_KEY);
    setConfig(DEFAULT_CONFIG);
    setSaved(false);
  };

  return (
    <form
      onSubmit={handleSave}
      className="max-w-xl mx-auto p-6 bg-slate-900 text-slate-100 rounded-xl border border-slate-700 space-y-4"
    >
      <h2 className="text-xl font-semibold">BYOK API & Server Settings</h2>
      <p className="text-xs text-slate-400">
        Your API key is stored locally in your browser and sent directly via X-API-Key, X-Model, and X-Base-URL headers.
      </p>

      <div>
        <label className="block text-sm font-medium mb-1">Personal API Key (X-API-Key)</label>
        <input
          type="password"
          value={config.apiKey}
          onChange={(e) => setConfig({ ...config, apiKey: e.target.value })}
          placeholder="sk-..."
          required
          className="w-full px-3 py-2 rounded bg-slate-800 border border-slate-600 text-sm"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Model Name (X-Model)</label>
        <input
          type="text"
          value={config.model}
          onChange={(e) => setConfig({ ...config, model: e.target.value })}
          placeholder="gpt-4o-mini"
          className="w-full px-3 py-2 rounded bg-slate-800 border border-slate-600 text-sm"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">LLM Base URL (X-Base-URL)</label>
        <input
          type="url"
          value={config.baseUrl}
          onChange={(e) => setConfig({ ...config, baseUrl: e.target.value })}
          placeholder="https://api.openai.com/v1"
          className="w-full px-3 py-2 rounded bg-slate-800 border border-slate-600 text-sm"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Backend Server URL</label>
        <input
          type="url"
          value={config.backendUrl}
          onChange={(e) => setConfig({ ...config, backendUrl: e.target.value })}
          placeholder="http://localhost:8000"
          className="w-full px-3 py-2 rounded bg-slate-800 border border-slate-600 text-sm"
        />
      </div>

      <div className="flex items-center gap-3 pt-2">
        <button
          type="submit"
          className="px-4 py-2 rounded bg-emerald-600 hover:bg-emerald-500 text-sm font-medium"
        >
          Save Settings
        </button>
        <button
          type="button"
          onClick={handleClear}
          className="px-4 py-2 rounded bg-slate-700 hover:bg-slate-600 text-sm"
        >
          Clear
        </button>
        {saved && <span className="text-emerald-400 text-sm">Saved in browser!</span>}
      </div>
    </form>
  );
};

export default ApiKeySettings;
