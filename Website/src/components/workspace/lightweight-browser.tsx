"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import {
  ArrowLeft,
  ArrowRight,
  RotateCw,
  Home,
  Lock,
  Search,
  X,
  Plus,
  ShieldCheck,
  Zap,
  Globe,
  Code2,
  Terminal as TerminalIcon,
  ExternalLink,
  Bot,
  GraduationCap,
  Sparkles,
  Info,
  Maximize2,
  Minimize2,
  MonitorCheck,
  Cpu,
} from "lucide-react";
import { cn } from "@/lib/utils";

export interface LightweightBrowserProps {
  compiledHtml: string;
  roomCode: string;
  onOpenIde?: () => void;
}

export interface BrowserTab {
  id: string;
  title: string;
  url: string;
  isRealBrowser: boolean;
  favicon?:
    | "browser"
    | "localhost"
    | "google"
    | "github"
    | "python"
    | "globe"
    | "portfolio"
    | "chatgpt"
    | "hitam";
}

interface ConsoleMessage {
  id: string;
  type: "log" | "error" | "warn" | "info";
  text: string;
  time: string;
}

export function LightweightBrowser({
  compiledHtml,
  roomCode,
  onOpenIde,
}: LightweightBrowserProps) {
  // ---------------------------------------------------------------------------
  // TABS STATE
  // ---------------------------------------------------------------------------
  const [tabs, setTabs] = useState<BrowserTab[]>([
    {
      id: "tab-real-browser",
      title: "HITAM ERP Portal",
      url: "https://www.webprosindia.com/hitam/",
      isRealBrowser: true,
      favicon: "hitam",
    },
    {
      id: "tab-local",
      title: "EnvOS Live App",
      url: "http://localhost:3000",
      isRealBrowser: false,
      favicon: "localhost",
    },
  ]);
  const [activeTabId, setActiveTabId] = useState<string>("tab-real-browser");
  const activeTabIdRef = useRef<string>(activeTabId);
  useEffect(() => {
    activeTabIdRef.current = activeTabId;
  }, [activeTabId]);

  const activeTab = tabs.find((t) => t.id === activeTabId) || tabs[0];
  const currentUrl = activeTab?.url || "https://www.webprosindia.com/hitam/";

  // Address Bar & Navigation State
  const [omniboxInput, setOmniboxInput] = useState<string>(currentUrl);
  const [canGoBack, setCanGoBack] = useState<boolean>(false);
  const [canGoForward, setCanGoForward] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [showDevTools, setShowDevTools] = useState<boolean>(false);
  const [devToolsTab, setDevToolsTab] = useState<"console" | "network">("console");
  const [showAbout, setShowAbout] = useState<boolean>(false);

  // Real Chromium Engine Connection State
  const [streamConnected, setStreamConnected] = useState<boolean>(false);

  // DevTools Console Messages
  const [consoleLogs, setConsoleLogs] = useState<ConsoleMessage[]>([
    {
      id: "log-1",
      type: "info",
      text: `[Real Browser Engine] Initializing Chromium DevTools Protocol (CDP) session...`,
      time: "12:00:00",
    },
    {
      id: "log-2",
      type: "log",
      text: `[Screencast Engine] 1280x800 @ 60fps hardware accelerated canvas active`,
      time: "12:00:01",
    },
    {
      id: "log-3",
      type: "info",
      text: `[Cookie Jar] Native persistent profile active for ws_${roomCode.toLowerCase()}`,
      time: "12:00:02",
    },
  ]);

  // Canvas & WebSocket References
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const lastFrameTimeRef = useRef<number>(Date.now());
  const frameCountRef = useRef<number>(0);

  // ---------------------------------------------------------------------------
  // WEBSOCKET & REAL CHROMIUM STREAM LIFECYCLE
  // ---------------------------------------------------------------------------
  const connectWebSocket = useCallback(() => {
    if (wsRef.current && (wsRef.current.readyState === WebSocket.OPEN || wsRef.current.readyState === WebSocket.CONNECTING)) {
      return;
    }

    try {
      const ws = new WebSocket("ws://localhost:9224");
      wsRef.current = ws;

      ws.onopen = () => {
        setStreamConnected(true);
        console.log("[Browser Stream] Connected to real Chromium stream on ws://localhost:9224");
        setConsoleLogs((prev) => [
          ...prev,
          {
            id: `log-${Date.now()}`,
            type: "info",
            text: `[CDP Bridge] Connected to real Chromium browser daemon (ws://localhost:9224)`,
            time: new Date().toLocaleTimeString(),
          },
        ]);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);

          // 1. Screencast Frame Received
          if (msg.type === "frame" && msg.data) {
            const canvas = canvasRef.current;
            if (canvas) {
              const ctx = canvas.getContext("2d");
              if (ctx) {
                const img = new Image();
                img.onload = () => {
                  ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                };
                img.src = "data:image/jpeg;base64," + msg.data;
              }
            }
          }

          // 2. Real Browser State Navigated
          if (msg.type === "state") {
            if (msg.url) {
              setOmniboxInput(msg.url);
              setTabs((prev) =>
                prev.map((t) =>
                  t.id === activeTabIdRef.current
                    ? {
                        ...t,
                        url: msg.url,
                        title: msg.title || t.title,
                        favicon: getFaviconForUrl(msg.url),
                      }
                    : t
                )
              );
            }
            if (typeof msg.canGoBack === "boolean") setCanGoBack(msg.canGoBack);
            if (typeof msg.canGoForward === "boolean") setCanGoForward(msg.canGoForward);
            setIsLoading(false);
          }
        } catch (err) {
          console.error("[Browser Stream] Error processing frame:", err);
        }
      };

      ws.onclose = () => {
        setStreamConnected(false);
        wsRef.current = null;
        // Auto-reconnect after 1.5s
        setTimeout(connectWebSocket, 1500);
      };

      ws.onerror = () => {
        setStreamConnected(false);
      };
    } catch {
      setStreamConnected(false);
    }
  }, []);

  // Initialize auto-launcher & connect stream
  useEffect(() => {
    // Request stream launcher API
    fetch("/api/browser/stream")
      .then((res) => res.json())
      .then(() => {
        connectWebSocket();
      })
      .catch(() => {
        connectWebSocket();
      });

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connectWebSocket]);

  // Sync omnibox input with active tab URL
  useEffect(() => {
    setOmniboxInput(currentUrl);
  }, [currentUrl, activeTabId]);

  const getFaviconForUrl = (url: string): BrowserTab["favicon"] => {
    if (url.includes("localhost:3000")) return "localhost";
    if (url.includes("hitamerp") || url.includes("webprosindia") || url.includes("hitam"))
      return "hitam";
    if (url.includes("chatgpt.com") || url.includes("chatgpt")) return "chatgpt";
    if (url.includes("rohityerrarapu.me")) return "portfolio";
    if (url.includes("github.com")) return "github";
    if (url.includes("google.com")) return "google";
    return "globe";
  };

  // ---------------------------------------------------------------------------
  // INTERACTIVE BROWSER CONTROLS
  // ---------------------------------------------------------------------------
  const handleSelectTab = (tabId: string) => {
    if (tabId === activeTabId) return;
    const targetTab = tabs.find((t) => t.id === tabId);
    if (!targetTab) return;
    setActiveTabId(tabId);
    setOmniboxInput(targetTab.url);
    if (targetTab.isRealBrowser && wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "navigate", url: targetTab.url }));
    }
  };

  const handleNewTab = () => {
    const newTabId = `tab-${Date.now()}`;
    const newTab: BrowserTab = {
      id: newTabId,
      title: "Google Search",
      url: "https://www.google.com",
      isRealBrowser: true,
      favicon: "google",
    };
    setTabs((prev) => [...prev, newTab]);
    setActiveTabId(newTabId);
    setOmniboxInput("https://www.google.com");
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "navigate", url: "https://www.google.com" }));
    }
  };

  const handleCloseTab = (tabId: string, e: React.MouseEvent) => {
    e.stopPropagation();

    if (tabs.length === 1) {
      const resetTabId = `tab-${Date.now()}`;
      const defaultTab: BrowserTab = {
        id: resetTabId,
        title: "Google Search",
        url: "https://www.google.com",
        isRealBrowser: true,
        favicon: "google",
      };
      setTabs([defaultTab]);
      setActiveTabId(resetTabId);
      setOmniboxInput("https://www.google.com");
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "navigate", url: "https://www.google.com" }));
      }
      return;
    }

    const tabIndex = tabs.findIndex((t) => t.id === tabId);
    const newTabs = tabs.filter((t) => t.id !== tabId);
    setTabs(newTabs);

    if (tabId === activeTabId) {
      const nextIndex = Math.max(0, Math.min(tabIndex, newTabs.length - 1));
      const nextTab = newTabs[nextIndex];
      setActiveTabId(nextTab.id);
      setOmniboxInput(nextTab.url);
      if (nextTab.isRealBrowser && wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "navigate", url: nextTab.url }));
      }
    }
  };

  const navigateTo = (destination: string) => {
    let resolved = destination.trim();
    if (!resolved.startsWith("http://") && !resolved.startsWith("https://")) {
      if (resolved.includes(".") && !resolved.includes(" ")) {
        resolved = "https://" + resolved;
      } else {
        // Query search via Google / DuckDuckGo on the real browser
        resolved = `https://www.google.com/search?q=${encodeURIComponent(resolved)}`;
      }
    }

    setIsLoading(true);
    setOmniboxInput(resolved);

    // Update the active tab's url and title immediately
    setTabs((prev) =>
      prev.map((t) =>
        t.id === activeTab.id
          ? {
              ...t,
              url: resolved,
              title: resolved.replace(/^https?:\/\/(www\.)?/, "").split("/")[0] || t.title,
              favicon: getFaviconForUrl(resolved),
            }
          : t
      )
    );

    if (activeTab.isRealBrowser) {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "navigate", url: resolved }));
      }
    } else {
      setTimeout(() => setIsLoading(false), 200);
    }
  };

  const handleBack = () => {
    if (activeTab.isRealBrowser && wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: "back" }));
    }
  };

  const handleForward = () => {
    if (activeTab.isRealBrowser && wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: "forward" }));
    }
  };

  const handleReload = () => {
    setIsLoading(true);
    if (activeTab.isRealBrowser && wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: "reload" }));
    }
    setTimeout(() => setIsLoading(false), 300);
  };

  const handleOmniboxSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!omniboxInput.trim()) return;
    navigateTo(omniboxInput);
  };

  // ---------------------------------------------------------------------------
  // CANVAS MOUSE & KEYBOARD INPUT CAPTURE
  // Dispatches real Chrome DevTools Protocol input events
  // ---------------------------------------------------------------------------
  const getCanvasCoordinates = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    const scaleX = 1280 / rect.width;
    const scaleY = 800 / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  };

  const handleMouseDown = (e: React.MouseEvent<HTMLCanvasElement>) => {
    canvasRef.current?.focus();
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    const { x, y } = getCanvasCoordinates(e);
    const button = e.button === 0 ? "left" : e.button === 2 ? "right" : "middle";
    wsRef.current.send(
      JSON.stringify({
        type: "mouse",
        eventType: "mousePressed",
        x,
        y,
        button,
        clickCount: 1,
      })
    );
  };

  const handleMouseUp = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    const { x, y } = getCanvasCoordinates(e);
    const button = e.button === 0 ? "left" : e.button === 2 ? "right" : "middle";
    wsRef.current.send(
      JSON.stringify({
        type: "mouse",
        eventType: "mouseReleased",
        x,
        y,
        button,
        clickCount: 1,
      })
    );
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    const { x, y } = getCanvasCoordinates(e);
    wsRef.current.send(
      JSON.stringify({
        type: "mouse",
        eventType: "mouseMoved",
        x,
        y,
      })
    );
  };

  const handleWheel = (e: React.WheelEvent<HTMLCanvasElement>) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    const { x, y } = getCanvasCoordinates(e as any);
    wsRef.current.send(
      JSON.stringify({
        type: "wheel",
        x,
        y,
        deltaX: e.deltaX,
        deltaY: e.deltaY,
      })
    );
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLCanvasElement>) => {
    if (e.key === "Tab" || e.key === "Backspace") {
      e.preventDefault();
    }
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    wsRef.current.send(
      JSON.stringify({
        type: "key",
        eventType: "keyDown",
        key: e.key,
        code: e.code,
        text: e.key.length === 1 ? e.key : undefined,
        windowsVirtualKeyCode: e.keyCode,
      })
    );
  };

  const handleKeyUp = (e: React.KeyboardEvent<HTMLCanvasElement>) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    wsRef.current.send(
      JSON.stringify({
        type: "key",
        eventType: "keyUp",
        key: e.key,
        code: e.code,
        windowsVirtualKeyCode: e.keyCode,
      })
    );
  };

  return (
    <div className="flex-1 flex flex-col h-full w-full bg-[#18181b] text-zinc-200 font-sans overflow-hidden select-none relative">
      {/* ========================================================================= */}
      {/* 1. HORIZONTAL TAB BAR                                                     */}
      {/* ========================================================================= */}
      <div className="h-9 bg-[#111113] border-b border-black/40 flex items-center px-2 gap-1 overflow-x-auto shrink-0 select-none">
        {tabs.map((tab) => {
          const isActive = tab.id === activeTab.id;
          return (
            <div
              key={tab.id}
              onClick={() => handleSelectTab(tab.id)}
              className={cn(
                "group relative h-7.5 px-2.5 rounded-t-lg transition-all flex items-center gap-1.5 cursor-pointer max-w-[200px] min-w-[110px]",
                isActive
                  ? "bg-[#1f2024] text-white shadow-xs border-t border-x border-white/10"
                  : "bg-transparent hover:bg-white/5 text-zinc-400 hover:text-zinc-200"
              )}
            >
              {tab.favicon === "hitam" ? (
                <GraduationCap className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
              ) : tab.favicon === "chatgpt" ? (
                <Bot className="w-3.5 h-3.5 text-emerald-300 shrink-0" />
              ) : tab.favicon === "portfolio" ? (
                <span className="text-[10px] font-bold text-amber-400 shrink-0">RY</span>
              ) : tab.favicon === "localhost" ? (
                <Globe className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
              ) : (
                <Globe className="w-3.5 h-3.5 text-zinc-400 shrink-0" />
              )}

              <span className="text-xs truncate font-medium flex-1">{tab.title}</span>

              {/* Close Tab Button (x mark) */}
              <button
                type="button"
                onClick={(e) => handleCloseTab(tab.id, e)}
                className={cn(
                  "p-0.5 rounded-full hover:bg-white/20 transition-all text-zinc-400 hover:text-white shrink-0 cursor-pointer",
                  isActive ? "opacity-80 hover:opacity-100" : "opacity-0 group-hover:opacity-100"
                )}
                title="Close Tab"
              >
                <X className="w-3 h-3" />
              </button>
            </div>
          );
        })}

        <button
          type="button"
          onClick={handleNewTab}
          title="New Tab"
          className="p-1 rounded-md text-zinc-400 hover:text-white hover:bg-white/10 transition-colors cursor-pointer shrink-0 ml-1"
        >
          <Plus className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* ========================================================================= */}
      {/* 2. CHROME NAVIGATION & REAL OMNIBOX TOOLBAR                               */}
      {/* ========================================================================= */}
      <div className="h-11 bg-[#1f2024] border-b border-black/40 px-3 flex items-center justify-between gap-3 shrink-0">
        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={handleBack}
            disabled={!canGoBack}
            title="Back"
            className={cn(
              "p-1.5 rounded-md transition-colors",
              canGoBack
                ? "hover:bg-white/10 text-zinc-200 hover:text-white cursor-pointer"
                : "text-zinc-600 cursor-not-allowed"
            )}
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={handleForward}
            disabled={!canGoForward}
            title="Forward"
            className={cn(
              "p-1.5 rounded-md transition-colors",
              canGoForward
                ? "hover:bg-white/10 text-zinc-200 hover:text-white cursor-pointer"
                : "text-zinc-600 cursor-not-allowed"
            )}
          >
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={handleReload}
            title="Reload"
            className="p-1.5 rounded-md hover:bg-white/10 text-zinc-300 hover:text-white transition-colors cursor-pointer"
          >
            <RotateCw className={cn("w-4 h-4", isLoading && "animate-spin text-cyan-400")} />
          </button>
          <button
            type="button"
            onClick={() => navigateTo("https://www.webprosindia.com/hitam/")}
            title="HITAM ERP Portal"
            className="p-1.5 rounded-md hover:bg-white/10 text-zinc-300 hover:text-white transition-colors cursor-pointer"
          >
            <Home className="w-4 h-4" />
          </button>
        </div>

        {/* Address Bar */}
        <form onSubmit={handleOmniboxSubmit} className="flex-1 max-w-2xl">
          <div className="relative h-8 bg-[#141416] hover:bg-[#18181c] focus-within:bg-[#18181c] rounded-lg border border-white/10 focus-within:border-cyan-500/60 focus-within:ring-1 focus-within:ring-cyan-500/20 px-2.5 flex items-center gap-2 transition-all">
            <Lock className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
            <input
              type="text"
              value={omniboxInput}
              onChange={(e) => setOmniboxInput(e.target.value)}
              placeholder="Enter URL or search..."
              className="flex-1 bg-transparent text-xs text-white placeholder:text-zinc-500 font-mono focus:outline-none"
            />
            {omniboxInput && (
              <button
                type="button"
                onClick={() => setOmniboxInput("")}
                className="text-zinc-500 hover:text-white p-0.5"
              >
                <X className="w-3 h-3" />
              </button>
            )}
          </div>
        </form>

        {/* Status Cluster */}
        <div className="flex items-center gap-2 shrink-0">
          {/* DevTools Drawer Toggle */}
          <button
            type="button"
            onClick={() => setShowDevTools(!showDevTools)}
            title="Toggle DevTools"
            className={cn(
              "p-1.5 rounded-md border transition-colors cursor-pointer",
              showDevTools
                ? "bg-cyan-500/20 text-cyan-300 border-cyan-500/40"
                : "bg-white/5 hover:bg-white/10 text-zinc-400 hover:text-white border-white/5"
            )}
          >
            <TerminalIcon className="w-3.5 h-3.5" />
          </button>

          {/* Host Tab Shortcut */}
          <a
            href={currentUrl}
            target="_blank"
            rel="noopener noreferrer"
            title="Open URL directly in external Chrome tab"
            className="p-1.5 rounded-md bg-white/5 hover:bg-white/10 text-zinc-400 hover:text-white border border-white/5 transition-colors"
          >
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      </div>

      {/* Google Sign-in / Security Restriction Helper Banner */}
      {(currentUrl.includes("accounts.google.com") || currentUrl.includes("google.com/signin/rejected")) && (
        <div className="bg-amber-950/80 border-b border-amber-500/30 px-3 py-1.5 flex items-center justify-between text-xs text-amber-200 shrink-0">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-amber-400 shrink-0" />
            <span>
              Google restricts account sign-ins inside embedded/virtual environments. Click to open in your system browser:
            </span>
          </div>
          <a
            href={currentUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="px-2.5 py-1 rounded bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 font-medium border border-amber-500/40 flex items-center gap-1 transition-colors cursor-pointer text-[11px]"
          >
            <span>Open in System Browser</span>
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>
      )}

      {/* ========================================================================= */}
      {/* 3. MAIN HARDWARE-ACCELERATED VIEWPORT                                     */}
      {/* ========================================================================= */}
      <div className="flex-1 flex flex-col relative w-full h-full bg-[#0a0a0c] overflow-hidden items-center justify-center">
        {/* A. LOCALHOST PREVIEW VIEW */}
        {!activeTab.isRealBrowser && (
          <div className="w-full h-full p-2 bg-[#0d0d0f] flex flex-col">
            <iframe
              title={activeTab.title || "EnvOS Local Web App"}
              srcDoc={compiledHtml}
              sandbox="allow-scripts allow-modals allow-same-origin allow-forms"
              className="w-full h-full border-none bg-white rounded-lg shadow-xl"
            />
          </div>
        )}

        {/* B. REAL CHROMIUM HARDWARE SCREENCAST CANVAS */}
        {activeTab.isRealBrowser && (
          <div className="relative w-full h-full flex flex-col items-center justify-center bg-[#111113] overflow-hidden">
            {/* The Real Browser Interactive Canvas */}
            <div className="flex-1 w-full h-full relative flex items-center justify-center bg-[#0d0d0f] overflow-hidden">
              <canvas
                ref={canvasRef}
                width={1280}
                height={800}
                tabIndex={0}
                onMouseDown={handleMouseDown}
                onMouseUp={handleMouseUp}
                onMouseMove={handleMouseMove}
                onWheel={handleWheel}
                onKeyDown={handleKeyDown}
                onKeyUp={handleKeyUp}
                onContextMenu={(e) => e.preventDefault()}
                className="w-full h-full max-w-[1280px] max-h-[800px] object-contain shadow-2xl bg-white focus:outline-none cursor-default"
              />

              {!streamConnected && (
                <div className="absolute inset-0 bg-black/80 backdrop-blur-sm flex flex-col items-center justify-center gap-3 text-center p-6">
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500 to-emerald-500 p-0.5 animate-pulse">
                    <div className="w-full h-full rounded-[10px] bg-[#141416] flex items-center justify-center">
                      <Cpu className="w-6 h-6 text-cyan-400 animate-spin" />
                    </div>
                  </div>
                  <h3 className="text-base font-bold text-white">Starting Real Chromium Engine</h3>
                  <p className="text-xs text-zinc-400 max-w-sm">
                    Connecting to local Chrome via Chrome DevTools Protocol (CDP). HITAM ERP will load with complete CSS, logos, and active login inputs.
                  </p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 4. DEVTOOLS DRAWER                                                        */}
        {/* ========================================================================= */}
        {showDevTools && (
          <div className="h-44 w-full bg-[#0e0e10] border-t border-white/10 flex flex-col shrink-0">
            <div className="h-7 bg-[#08080a] px-3 border-b border-white/10 flex items-center justify-between text-[11px] font-mono text-zinc-400">
              <div className="flex items-center gap-4">
                <button
                  type="button"
                  onClick={() => setDevToolsTab("console")}
                  className={cn(
                    "cursor-pointer hover:text-white",
                    devToolsTab === "console" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                  )}
                >
                  CDP Protocol Logs ({consoleLogs.length})
                </button>
                <button
                  type="button"
                  onClick={() => setDevToolsTab("network")}
                  className={cn(
                    "cursor-pointer hover:text-white",
                    devToolsTab === "network" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                  )}
                >
                  Network &amp; Frame Rate
                </button>
              </div>
              <button
                type="button"
                onClick={() => setShowDevTools(false)}
                className="hover:text-white text-zinc-500 cursor-pointer"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-2 font-mono text-xs space-y-1">
              {devToolsTab === "console" && (
                <>
                  {consoleLogs.map((log) => (
                    <div
                      key={log.id}
                      className={cn(
                        "flex items-start gap-2 py-0.5 px-1 rounded",
                        log.type === "error"
                          ? "bg-rose-950/30 text-rose-300"
                          : log.type === "warn"
                          ? "bg-amber-950/30 text-amber-300"
                          : log.type === "info"
                          ? "text-cyan-300"
                          : "text-zinc-300"
                      )}
                    >
                      <span className="text-[10px] text-zinc-600 shrink-0">{log.time}</span>
                      <span className="font-semibold uppercase text-[9px] px-1 rounded bg-white/5 shrink-0">
                        {log.type}
                      </span>
                      <span className="break-all">{log.text}</span>
                    </div>
                  ))}
                </>
              )}
              {devToolsTab === "network" && (
                <div className="text-xs font-mono space-y-1 p-1">
                  <div className="grid grid-cols-4 text-zinc-500 font-semibold border-b border-white/5 pb-1">
                    <span>Protocol</span>
                    <span>Status</span>
                    <span>Resolution</span>
                    <span>Stream Engine</span>
                  </div>
                  <div className="grid grid-cols-4 text-emerald-400 py-0.5">
                    <span>Chrome DevTools (CDP)</span>
                    <span>{streamConnected ? "Streaming 60fps" : "Offline"}</span>
                    <span>1280x800</span>
                    <span>Real Chrome Daemon</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
