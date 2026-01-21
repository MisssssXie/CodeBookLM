"use client";

import { useState, useEffect } from "react";
import ModuleCard from "@/components/ModuleCard";
import Mermaid from "@/components/Mermaid";
import { LayoutGrid, AlertCircle, Play, Loader2, Activity } from "lucide-react";

interface ModuleData {
  id: string;
  title: string;
  description: string;
  chart: string;
  files: string[];
}

export default function Home() {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [data, setData] = useState<ModuleData[]>([]);
  const [loading, setLoading] = useState(true);
  const [isScanning, setIsScanning] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/modules');
      const json = await res.json();
      if (Array.isArray(json)) {
        setData(json);
        if (json.length > 0 && !selectedId) {
          setSelectedId(json[0].id);
        }
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const triggerScan = async () => {
    const url = prompt("請輸入 Gitea 或 GitHub Repository URL (https://...):");
    if (!url) return;

    setIsScanning(true);
    try {
      // This calls the Python Scanner Proxy or directly if we use rewrites. 
      // For now, let's assume we call Python API directly via localhost:8000 (CORS needed) or Proxy.
      // To keep it simple, we'll assume user runs Python locally and we hit it.
      // In production, Next.js rewrite or backend service is better.
      const res = await fetch('http://localhost:8000/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      });
      const result = await res.json();
      if (result.status === "error") {
        alert(`掃描失敗: ${result.message}`);
      } else {
        alert(`掃描完成！發現 ${result.modules_count} 個模組。`);
        fetchData(); // Reload
      }
    } catch (e) {
      alert("掃描失敗，請確認 Scanner 是否已啟動 (localhost:8000)");
      console.error(e);
    } finally {
      setIsScanning(false);
    }
  };

  const currentModule = data.find(m => m.id === selectedId);

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <header className="mb-10 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight flex items-center gap-2">
            <Activity className="text-blue-600" />
            CodeBookLM <span className="text-slate-400 font-light text-xl">| 專案全景圖</span>
          </h1>
          <p className="text-slate-500 mt-2">
            即時監控 Gitea 專案代碼，自動生成功能模組地圖與業務流程。
          </p>
        </div>
        <button
          onClick={triggerScan}
          disabled={isScanning}
          className="flex items-center gap-2 bg-slate-900 text-white px-5 py-3 rounded-xl hover:bg-slate-700 disabled:opacity-50 transition"
        >
          {isScanning ? <Loader2 className="animate-spin" /> : <Play size={16} />}
          {isScanning ? "正在掃描中..." : "開始掃描新專案"}
        </button>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left/Top: Module List */}
        <div className="lg:col-span-4 space-y-4">
          <div className="flex items-center gap-2 text-slate-700 font-semibold mb-4">
            <LayoutGrid size={20} />
            <h2>功能模組列表 (The Map)</h2>
          </div>

          {loading && <p className="text-slate-400">載入中...</p>}
          {!loading && data.length === 0 && (
            <div className="p-8 border-2 border-dashed border-slate-300 rounded-xl text-center text-slate-400">
              <AlertCircle className="mx-auto mb-2" />
              <p>尚未有資料，請點擊右上方按鈕開始掃描</p>
            </div>
          )}

          <div className="grid gap-3">
            {data.map((m) => (
              <ModuleCard
                key={m.id}
                title={m.title}
                description={m.description}
                isActive={selectedId === m.id}
                onClick={() => setSelectedId(m.id)}
              />
            ))}
          </div>
        </div>

        {/* Right/Bottom: Detail & Flowchart */}
        <div className="lg:col-span-8">
          {currentModule ? (
            <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 h-full flex flex-col">
              <div className="mb-6 pb-6 border-b border-slate-100">
                <h2 className="text-2xl font-bold text-slate-800 mb-2">{currentModule.title}</h2>
                <p className="text-slate-600">{currentModule.description}</p>
                <div className="mt-4 flex gap-2 overflow-x-auto pb-2">
                  {currentModule.files?.slice(0, 5).map(f => (
                    <span key={f} className="text-xs bg-slate-100 px-2 py-1 rounded text-slate-500 font-mono">
                      {f.split('/').pop()}
                    </span>
                  ))}
                  {currentModule.files?.length > 5 && <span className="text-xs text-slate-400 self-center">+{currentModule.files.length - 5} files</span>}
                </div>
              </div>

              <div className="flex-1 min-h-[400px]">
                <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">核心流程圖 (Core Flow)</h3>
                <Mermaid chart={currentModule.chart} />
              </div>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-slate-400 bg-white rounded-2xl border border-slate-100">
              請選擇一個模組以查看詳細資訊
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
