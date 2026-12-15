"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  ArrowLeft,
  ArrowRight,
  RotateCw,
  Home,
  Lock,
  Search,
  X,
  Plus,
  Star,
  Columns2,
  Minimize2,
  PanelLeftClose,
  PanelLeftOpen,
  Laptop,
  Tablet,
  Smartphone,
  ExternalLink,
  Code2,
  Terminal as TerminalIcon,
  Globe,
  BookOpen,
  Eye,
  SlidersHorizontal,
  Info,
  Shield,
  Layers,
  Sparkles,
  Bot,
  GraduationCap,
  Menu,
} from "lucide-react";
import { cn } from "@/lib/utils";

export interface ZenBrowserProps {
  compiledHtml: string;
  roomCode: string;
  onOpenIde?: () => void;
}

export interface ZenTab {
  id: string;
  title: string;
  url: string;
  favicon?: "zen" | "localhost" | "google" | "github" | "python" | "globe" | "portfolio" | "chatgpt" | "hitam";
  history: string[];
  historyIndex: number;
}

export interface ZenWorkspace {
  id: string;
  name: string;
  icon: "dev" | "web" | "research" | "student";
  color: string;
  tabs: ZenTab[];
  activeTabId: string;
}

interface ConsoleMessage {
  id: string;
  type: "log" | "error" | "warn" | "info";
  text: string;
  time: string;
}

export function ZenBrowser({
  compiledHtml,
  roomCode,
  onOpenIde,
}: ZenBrowserProps) {
  // ---------------------------------------------------------------------------
  // 1. ZEN WORKSPACES (Directly ported from src/zen/workspaces/ZenWorkspaces.mjs)
  // ---------------------------------------------------------------------------
  const [workspaces, setWorkspaces] = useState<ZenWorkspace[]>([
    {
      id: "ws-dev",
      name: "Development",
      icon: "dev",
      color: "#38bdf8", // Zen Cyan
      tabs: [
        {
          id: "tab-local",
          title: "EnvOS Live App",
          url: "http://localhost:3000",
          favicon: "localhost",
          history: ["http://localhost:3000"],
          historyIndex: 0,
        },
        {
          id: "tab-zen-newtab",
          title: "New Tab - Zen",
          url: "zen://newtab",
          favicon: "zen",
          history: ["zen://newtab"],
          historyIndex: 0,
        },
      ],
      activeTabId: "tab-local",
    },
    {
      id: "ws-general",
      name: "Personal & Campus",
      icon: "student",
      color: "#f59e0b", // Amber
      tabs: [
        {
          id: "tab-rohit",
          title: "Rohit Yerrarapu Portfolio",
          url: "https://rohityerrarapu.me",
          favicon: "portfolio",
          history: ["https://rohityerrarapu.me"],
          historyIndex: 0,
        },
        {
          id: "tab-hitam",
          title: "HITAM ERP Login",
          url: "https://www.google.com/search?q=hitam+erp&igu=1",
          favicon: "hitam",
          history: ["https://www.google.com/search?q=hitam+erp&igu=1"],
          historyIndex: 0,
        },
        {
          id: "tab-chatgpt",
          title: "ChatGPT",
          url: "https://chatgpt.com",
          favicon: "chatgpt",
          history: ["https://chatgpt.com"],
          historyIndex: 0,
        },
      ],
      activeTabId: "tab-rohit",
    },
    {
      id: "ws-research",
      name: "Open Source & Docs",
      icon: "research",
      color: "#a855f7", // Zen Purple
      tabs: [
        {
          id: "tab-zen-repo",
          title: "GitHub - zen-browser/desktop",
          url: "https://github.com/zen-browser/desktop",
          favicon: "github",
          history: ["https://github.com/zen-browser/desktop"],
          historyIndex: 0,
        },
        {
          id: "tab-python",
          title: "Python Docs",
          url: "https://docs.python.org/3/",
          favicon: "python",
          history: ["https://docs.python.org/3/"],
          historyIndex: 0,
        },
      ],
      activeTabId: "tab-zen-repo",
    },
  ]);

  const [activeWorkspaceId, setActiveWorkspaceId] = useState<string>("ws-dev");

  // Get active workspace
  const currentWorkspace =
    workspaces.find((w) => w.id === activeWorkspaceId) || workspaces[0];

  const updateCurrentWorkspace = (
    updater: (ws: ZenWorkspace) => ZenWorkspace
  ) => {
    setWorkspaces((prev) =>
      prev.map((w) => (w.id === activeWorkspaceId ? updater(w) : w))
    );
  };

  // Active Tab
  const activeTab =
    currentWorkspace.tabs.find((t) => t.id === currentWorkspace.activeTabId) ||
    currentWorkspace.tabs[0] || {
      id: "fallback",
      title: "New Tab - Zen",
      url: "zen://newtab",
      favicon: "zen",
      history: ["zen://newtab"],
      historyIndex: 0,
    };

  // ---------------------------------------------------------------------------
  // 2. ZEN SPLIT VIEW (src/zen/split-view/)
  // ---------------------------------------------------------------------------
  const [isSplitView, setIsSplitView] = useState<boolean>(false);
  const [splitTabId, setSplitTabId] = useState<string>("tab-zen-newtab");
  const splitTab =
    currentWorkspace.tabs.find((t) => t.id === splitTabId) ||
    currentWorkspace.tabs[1] ||
    activeTab;

  // ---------------------------------------------------------------------------
  // 3. ZEN GLANCE (src/zen/glance/) - Picture-in-Picture Floating Preview Sheet
  // ---------------------------------------------------------------------------
  const [glanceUrl, setGlanceUrl] = useState<string | null>(null);
  const [glanceTitle, setGlanceTitle] = useState<string>("Zen Glance Preview");

  // ---------------------------------------------------------------------------
  // 4. ZEN COMPACT MODE (src/zen/compact-mode/)
  // ---------------------------------------------------------------------------
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState<boolean>(false);

  // ---------------------------------------------------------------------------
  // 5. ZEN THEMES & STYLING (--zen-primary-color, --zen-colors-*)
  // ---------------------------------------------------------------------------
  const [zenTheme, setZenTheme] = useState<"cyan" | "purple" | "emerald" | "amber">("cyan");
  const themeColors = {
    cyan: { primary: "#38bdf8", accent: "rgba(56, 189, 248, 0.15)", border: "rgba(56, 189, 248, 0.4)" },
    purple: { primary: "#a855f7", accent: "rgba(168, 85, 247, 0.15)", border: "rgba(168, 85, 247, 0.4)" },
    emerald: { primary: "#22c55e", accent: "rgba(34, 197, 94, 0.15)", border: "rgba(34, 197, 94, 0.4)" },
    amber: { primary: "#f59e0b", accent: "rgba(245, 158, 11, 0.15)", border: "rgba(245, 158, 11, 0.4)" },
  };

  // ---------------------------------------------------------------------------
  // Controls & Navigation State
  // ---------------------------------------------------------------------------
  const currentUrl = activeTab?.url || "http://localhost:3000";
  const [omniboxInput, setOmniboxInput] = useState<string>(currentUrl);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [reloadKey, setReloadKey] = useState<number>(0);
  const [isBookmarked, setIsBookmarked] = useState<boolean>(false);
  const [viewportMode, setViewportMode] = useState<"desktop" | "tablet" | "mobile">("desktop");
  const [showDevTools, setShowDevTools] = useState<boolean>(false);
  const [devToolsTab, setDevToolsTab] = useState<"console" | "elements" | "network">("console");
  const [showAboutZen, setShowAboutZen] = useState<boolean>(false);
  const [showZenMenu, setShowZenMenu] = useState<boolean>(false);

  // New tab start page search input
  const [newTabSearchInput, setNewTabSearchInput] = useState<string>("");

  // DevTools Console
  const [consoleLogs, setConsoleLogs] = useState<ConsoleMessage[]>([
    {
      id: "log-init-1",
      type: "info",
      text: `[Zen Browser / Gecko Engine] Attached to ws_${roomCode.toLowerCase()} server at http://localhost:3000`,
      time: "12:00:00",
    },
    {
      id: "log-init-2",
      type: "log",
      text: `[Zen Workspaces] Loaded 3 active workspaces (Development, Personal, Research)`,
      time: "12:00:01",
    },
    {
      id: "log-init-3",
      type: "info",
      text: `[Unrestricted Web Proxy] Live web proxy online • X-Frame-Options & CSP headers stripped`,
      time: "12:00:02",
    },
  ]);

  // Sync omnibox input when active tab changes
  useEffect(() => {
    setOmniboxInput(currentUrl === "zen://newtab" ? "" : currentUrl);
  }, [currentUrl, activeTab?.id]);

  // Handle iframe console messages
  useEffect(() => {
    const handleWindowMessage = (event: MessageEvent) => {
      if (event.data && event.data.type === "ENVOS_CONSOLE") {
        const time = new Date().toLocaleTimeString();
        const newMsg: ConsoleMessage = {
          id: `msg-${Date.now()}-${Math.random()}`,
          type: event.data.level || "log",
          text: event.data.messages?.join(" ") || "",
          time,
        };
        setConsoleLogs((prev) => [...prev.slice(-40), newMsg]);
      }
    };
    window.addEventListener("message", handleWindowMessage);
    return () => window.removeEventListener("message", handleWindowMessage);
  }, []);

  // History Navigation
  const canGoBack = activeTab ? activeTab.historyIndex > 0 : false;
  const canGoForward = activeTab
    ? activeTab.historyIndex < activeTab.history.length - 1
    : false;

  const handleBack = () => {
    if (!canGoBack || !activeTab) return;
    const nextIdx = activeTab.historyIndex - 1;
    const nextUrl = activeTab.history[nextIdx];
    updateCurrentWorkspace((ws) => ({
      ...ws,
      tabs: ws.tabs.map((t) =>
        t.id === activeTab.id
          ? {
              ...t,
              url: nextUrl,
              historyIndex: nextIdx,
              title: getTabTitleForUrl(nextUrl),
            }
          : t
      ),
    }));
    setOmniboxInput(nextUrl);
  };

  const handleForward = () => {
    if (!canGoForward || !activeTab) return;
    const nextIdx = activeTab.historyIndex + 1;
    const nextUrl = activeTab.history[nextIdx];
    updateCurrentWorkspace((ws) => ({
      ...ws,
      tabs: ws.tabs.map((t) =>
        t.id === activeTab.id
          ? {
              ...t,
              url: nextUrl,
              historyIndex: nextIdx,
              title: getTabTitleForUrl(nextUrl),
            }
          : t
      ),
    }));
    setOmniboxInput(nextUrl);
  };

  const getTabTitleForUrl = (url: string) => {
    if (url.includes("localhost:3000")) return "EnvOS Live App";
    if (url.includes("zen://newtab")) return "New Tab - Zen";
    if (url.includes("rohityerrarapu.me")) return "Rohit Yerrarapu";
    if (url.includes("hitamerp.in") || url.includes("hitam+erp")) return "HITAM ERP";
    if (url.includes("chatgpt.com") || url.includes("chatgpt")) return "ChatGPT";
    if (url.includes("github.com/zen-browser/desktop")) return "zen-browser/desktop";
    if (url.includes("google.com/search")) {
      try {
        const parsed = new URL(url);
        const q = parsed.searchParams.get("q");
        if (q) return `${q} - Google Search`;
      } catch {}
      return "Google Search";
    }
    return url.replace(/^https?:\/\//, "").replace(/\/$/, "");
  };

  // ---------------------------------------------------------------------------
  // FULLY FUNCTIONAL BROWSER ENGINE ROUTER
  // Handles:
  // 1. Direct URLs (e.g. "https://rohityerrarapu.me", "chatgpt.com", "hitamerp.in")
  // 2. Real Web Searches (e.g. "hitam erp", "chatgpt", "latest news") via real search engine
  // 3. Localhost internal apps ("localhost:3000")
  // ---------------------------------------------------------------------------
  const navigateTo = (
    destinationUrl: string,
    title?: string,
    targetTabId?: string
  ) => {
    const destTabId = targetTabId || activeTab.id;
    setIsLoading(true);
    let resolved = destinationUrl.trim();

    // Check if query is an address or a search query
    if (
      !resolved.startsWith("http://") &&
      !resolved.startsWith("https://") &&
      !resolved.startsWith("zen://")
    ) {
      // If it contains a dot and no spaces, it is a domain like "chatgpt.com", "hitamerp.in", "rohityerrarapu.me"
      if (resolved.includes(".") && !resolved.includes(" ")) {
        resolved = "https://" + resolved;
      } else {
        // Route to Google's official embeddable interactive search engine
        resolved = `https://www.google.com/search?q=${encodeURIComponent(resolved)}&igu=1`;
      }
    }

    let tabFavicon: ZenTab["favicon"] = "globe";
    if (resolved.includes("localhost")) tabFavicon = "localhost";
    else if (resolved.includes("zen://")) tabFavicon = "zen";
    else if (resolved.includes("rohityerrarapu.me")) tabFavicon = "portfolio";
    else if (resolved.includes("hitamerp") || resolved.includes("hitam")) tabFavicon = "hitam";
    else if (resolved.includes("chatgpt")) tabFavicon = "chatgpt";
    else if (resolved.includes("github.com")) tabFavicon = "github";
    else if (resolved.includes("python.org")) tabFavicon = "python";

    const tabTitle = title || getTabTitleForUrl(resolved);

    updateCurrentWorkspace((ws) => ({
      ...ws,
      tabs: ws.tabs.map((t) => {
        if (t.id !== destTabId) return t;
        const newHistory = [...t.history.slice(0, t.historyIndex + 1), resolved];
        return {
          ...t,
          url: resolved,
          title: tabTitle,
          favicon: tabFavicon,
          history: newHistory,
          historyIndex: newHistory.length - 1,
        };
      }),
    }));

    if (destTabId === activeTab.id) {
      if (resolved.includes("google.com/search?q=")) {
        try {
          const q = new URL(resolved).searchParams.get("q");
          setOmniboxInput(q || resolved);
        } catch {
          setOmniboxInput(resolved);
        }
      } else {
        setOmniboxInput(resolved);
      }
    }
    setReloadKey((k) => k + 1);
    setTimeout(() => setIsLoading(false), 300);
  };

  // Open a new tab in current workspace
  const handleNewTab = () => {
    const newId = `tab-${Date.now()}`;
    const newTab: ZenTab = {
      id: newId,
      title: "New Tab - Zen",
      url: "zen://newtab",
      favicon: "zen",
      history: ["zen://newtab"],
      historyIndex: 0,
    };
    updateCurrentWorkspace((ws) => ({
      ...ws,
      tabs: [...ws.tabs, newTab],
      activeTabId: newId,
    }));
  };

  // Close tab in current workspace
  const handleCloseTab = (tabId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    updateCurrentWorkspace((ws) => {
      if (ws.tabs.length <= 1) {
        return {
          ...ws,
          tabs: [
            {
              id: "tab-default",
              title: "New Tab - Zen",
              url: "zen://newtab",
              favicon: "zen",
              history: ["zen://newtab"],
              historyIndex: 0,
            },
          ],
          activeTabId: "tab-default",
        };
      }
      const idx = ws.tabs.findIndex((t) => t.id === tabId);
      const filtered = ws.tabs.filter((t) => t.id !== tabId);
      let nextActive = ws.activeTabId;
      if (ws.activeTabId === tabId) {
        const nextIndex = Math.max(0, idx - 1);
        nextActive = filtered[nextIndex].id;
      }
      return {
        ...ws,
        tabs: filtered,
        activeTabId: nextActive,
      };
    });
  };

  // Omnibox Submit
  const handleOmniboxSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!omniboxInput.trim()) return;
    navigateTo(omniboxInput);
  };

  // Open Zen Glance modal preview
  const openGlance = (url: string, title?: string) => {
    setGlanceUrl(url);
    setGlanceTitle(title || "Zen Glance Preview");
  };

  // Resolve proxy URL for external websites to eliminate X-Frame-Options blocks
  const getRenderUrl = (url: string) => {
    if (
      url.startsWith("http://localhost") ||
      url.startsWith("http://127.0.0.1") ||
      url.startsWith("zen://")
    ) {
      return url;
    }
    return `/api/browser/proxy?url=${encodeURIComponent(url)}`;
  };

  // Reusable Pane Renderer
  const renderPaneContent = (tab: ZenTab, isSecondary = false) => {
    const tabUrl = tab.url;
    const isLocal =
      tabUrl === "http://localhost:3000" ||
      tabUrl === "localhost:3000" ||
      tabUrl.includes("localhost:3000") ||
      tabUrl.includes("127.0.0.1:3000");

    const isNewTab = tabUrl === "zen://newtab" || tabUrl === "zen://search";
    const isExternal = !isLocal && !isNewTab;

    return (
      <div className="flex-1 flex flex-col relative w-full h-full bg-[#141518] overflow-hidden">
        {/* A. LOCALHOST DEV APP VIEW */}
        {isLocal && (
          <div className="flex-1 flex flex-col items-center justify-center p-2.5 overflow-hidden bg-[#0a0a0c]">
            <div
              className={cn(
                "h-full transition-all duration-300 rounded-xl overflow-hidden border border-white/10 shadow-2xl flex flex-col bg-white",
                !isSecondary && viewportMode === "desktop" && "w-full",
                !isSecondary && viewportMode === "tablet" && "w-[768px]",
                !isSecondary && viewportMode === "mobile" && "w-[375px]",
                isSecondary && "w-full"
              )}
            >
              <iframe
                key={`${compiledHtml.length}-${reloadKey}`}
                title="EnvOS Local Web App"
                srcDoc={compiledHtml}
                sandbox="allow-scripts allow-modals allow-same-origin allow-forms"
                className="w-full h-full border-none bg-white"
              />
            </div>
          </div>
        )}

        {/* B. ZEN NEW TAB & REAL SEARCH START PAGE */}
        {isNewTab && (
          <div className="flex-1 flex flex-col items-center justify-center px-4 overflow-y-auto bg-gradient-to-b from-[#141518] via-[#101114] to-[#0c0d10]">
            <div className="w-full max-w-lg flex flex-col items-center text-center -mt-6">
              {/* Zen Swirl Icon Logo */}
              <div className="mb-6 flex items-center justify-center gap-3">
                <div
                  className="w-14 h-14 rounded-2xl p-0.5 shadow-2xl transition-transform hover:scale-105"
                  style={{
                    background: `linear-gradient(135deg, ${themeColors[zenTheme].primary}, #818cf8, #c084fc)`,
                    boxShadow: `0 12px 30px ${themeColors[zenTheme].accent}`,
                  }}
                >
                  <div className="w-full h-full rounded-[14px] bg-[#121316] flex items-center justify-center">
                    <svg
                      viewBox="0 0 100 100"
                      className="w-8 h-8"
                      fill="none"
                      stroke={themeColors[zenTheme].primary}
                      strokeWidth="8"
                    >
                      <circle cx="50" cy="50" r="38" strokeDasharray="180 50" strokeLinecap="round" />
                      <circle cx="50" cy="50" r="22" stroke="white" strokeWidth="7" strokeDasharray="90 30" strokeLinecap="round" />
                    </svg>
                  </div>
                </div>
                <div className="text-left">
                  <div className="flex items-center gap-2">
                    <h2 className="text-2xl font-bold font-manrope text-white tracking-tight">Zen Browser</h2>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/10 text-cyan-300">
                      zen-browser/desktop
                    </span>
                  </div>
                  <p className="text-[11px] text-zinc-400 font-mono">
                    Full Web Engine &bull; Real Searches &bull; All Websites Unrestricted
                  </p>
                </div>
              </div>

              {/* Real Search Box */}
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (!newTabSearchInput.trim()) return;
                  navigateTo(newTabSearchInput, undefined, tab.id);
                }}
                className="w-full"
              >
                <div className="relative w-full h-12 bg-[#1a1b1f] hover:bg-[#202126] focus-within:bg-[#202126] border border-white/15 focus-within:border-cyan-500/60 focus-within:ring-2 focus-within:ring-cyan-500/20 rounded-2xl px-4 flex items-center gap-3 shadow-2xl transition-all">
                  <Search className="w-4 h-4 text-cyan-400 shrink-0" />
                  <input
                    type="text"
                    value={newTabSearchInput}
                    onChange={(e) => setNewTabSearchInput(e.target.value)}
                    placeholder="Search the web (e.g. 'hitam erp', 'chatgpt') or enter URL..."
                    className="flex-1 bg-transparent text-sm text-white placeholder:text-zinc-500 focus:outline-none font-manrope"
                    autoFocus={!isSecondary}
                  />
                  {newTabSearchInput && (
                    <button
                      type="button"
                      onClick={() => setNewTabSearchInput("")}
                      className="text-zinc-400 hover:text-white p-1"
                    >
                      <X className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>

                <div className="flex items-center justify-center gap-3 mt-4">
                  <button
                    type="submit"
                    className="px-5 py-2 rounded-xl text-white text-xs font-semibold shadow-lg transition-all cursor-pointer hover:brightness-110 active:scale-95"
                    style={{ backgroundColor: themeColors[zenTheme].primary }}
                  >
                    Search the Web
                  </button>
                  <button
                    type="button"
                    onClick={() => navigateTo("http://localhost:3000", "EnvOS Live App", tab.id)}
                    className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-zinc-300 text-xs font-medium border border-white/10 transition-colors cursor-pointer"
                  >
                    Open Localhost:3000
                  </button>
                </div>
              </form>

              {/* Pinned Essentials Grid */}
              <div className="grid grid-cols-5 gap-3 mt-8 w-full max-w-lg">
                {/* 1. Rohit Yerrarapu Portfolio */}
                <div className="relative group">
                  <button
                    type="button"
                    onClick={() => navigateTo("https://rohityerrarapu.me", "Rohit Yerrarapu", tab.id)}
                    className="w-full p-2.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/10 flex flex-col items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <span className="text-xs font-bold text-amber-400">RY</span>
                    <span className="text-[11px] text-zinc-300 font-medium truncate max-w-full">
                      Rohit Portfolio
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => openGlance("https://rohityerrarapu.me", "Rohit Yerrarapu")}
                    title="Preview with Zen Glance"
                    className="absolute -top-1.5 -right-1.5 p-1 rounded-full bg-cyan-600 hover:bg-cyan-500 text-white shadow opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer"
                  >
                    <Eye className="w-2.5 h-2.5" />
                  </button>
                </div>

                {/* 2. HITAM ERP */}
                <div className="relative group">
                  <button
                    type="button"
                    onClick={() => navigateTo("hitam erp", "HITAM ERP", tab.id)}
                    className="w-full p-2.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/10 flex flex-col items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <GraduationCap className="w-4 h-4 text-emerald-400" />
                    <span className="text-[11px] text-zinc-300 font-medium truncate max-w-full">
                      HITAM ERP
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => openGlance("https://www.google.com/search?q=hitam+erp&igu=1", "HITAM ERP Search")}
                    title="Preview with Zen Glance"
                    className="absolute -top-1.5 -right-1.5 p-1 rounded-full bg-cyan-600 hover:bg-cyan-500 text-white shadow opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer"
                  >
                    <Eye className="w-2.5 h-2.5" />
                  </button>
                </div>

                {/* 3. ChatGPT */}
                <div className="relative group">
                  <button
                    type="button"
                    onClick={() => navigateTo("https://chatgpt.com", "ChatGPT", tab.id)}
                    className="w-full p-2.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/10 flex flex-col items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <Bot className="w-4 h-4 text-emerald-300" />
                    <span className="text-[11px] text-zinc-300 font-medium truncate max-w-full">
                      ChatGPT
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => openGlance("https://chatgpt.com", "ChatGPT")}
                    title="Preview with Zen Glance"
                    className="absolute -top-1.5 -right-1.5 p-1 rounded-full bg-cyan-600 hover:bg-cyan-500 text-white shadow opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer"
                  >
                    <Eye className="w-2.5 h-2.5" />
                  </button>
                </div>

                {/* 4. Zen Browser GitHub */}
                <div className="relative group">
                  <button
                    type="button"
                    onClick={() => navigateTo("https://github.com/zen-browser/desktop", "Zen Browser Repo", tab.id)}
                    className="w-full p-2.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/10 flex flex-col items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <span className="text-xs font-bold text-cyan-400">ZEN</span>
                    <span className="text-[11px] text-zinc-300 font-medium truncate max-w-full">
                      Zen GitHub
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => openGlance("https://github.com/zen-browser/desktop", "zen-browser/desktop")}
                    title="Preview with Zen Glance"
                    className="absolute -top-1.5 -right-1.5 p-1 rounded-full bg-cyan-600 hover:bg-cyan-500 text-white shadow opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer"
                  >
                    <Eye className="w-2.5 h-2.5" />
                  </button>
                </div>

                {/* 5. Python Docs */}
                <div className="relative group">
                  <button
                    type="button"
                    onClick={() => navigateTo("https://docs.python.org/3/", "Python Docs", tab.id)}
                    className="w-full p-2.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/10 flex flex-col items-center gap-1.5 transition-all cursor-pointer"
                  >
                    <span className="text-xs font-bold text-purple-400">PY</span>
                    <span className="text-[11px] text-zinc-300 font-medium">Python</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* C. LIVE EXTERNAL WEBPAGE & REAL SEARCH RESULTS (Proxied through /api/browser/proxy) */}
        {isExternal && (
          <div className="flex-1 flex flex-col relative w-full h-full bg-[#101114] overflow-hidden">
            {/* Top Security & External Actions Strip */}
            <div className="h-7 bg-[#1c1d22] px-3 border-b border-black/40 flex items-center justify-between text-xs text-zinc-300 select-none shrink-0">
              <div className="flex items-center gap-2 truncate max-w-[65%]">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse shrink-0" />
                <span className="font-mono text-[11px] text-zinc-300 truncate">{tabUrl}</span>
                <span className="text-[10px] font-mono px-1 rounded bg-white/5 text-zinc-400 shrink-0">
                  Zen Web Engine
                </span>
              </div>
              <div className="flex items-center gap-2.5 shrink-0">
                <button
                  type="button"
                  onClick={() => openGlance(tabUrl, tab.title)}
                  className="flex items-center gap-1 text-[11px] text-purple-400 hover:text-purple-300 transition-colors cursor-pointer"
                  title="Open this in Zen Glance PIP view"
                >
                  <Eye className="w-3 h-3" />
                  <span>Glance</span>
                </button>
                <button
                  type="button"
                  onClick={() => setReloadKey((k) => k + 1)}
                  className="flex items-center gap-1 text-[11px] text-zinc-400 hover:text-white transition-colors cursor-pointer"
                  title="Reload this page"
                >
                  <RotateCw className="w-3 h-3" />
                  <span>Reload</span>
                </button>
                <a
                  href={tabUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 text-[11px] text-cyan-400 hover:text-cyan-300 transition-colors font-medium"
                  title="Open this site in your native host browser tab"
                >
                  <span>Host Tab</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>

            {/* Live Web Content Frame */}
            <div className="flex-1 relative w-full h-full bg-white">
              <iframe
                key={`${tabUrl}-${reloadKey}`}
                src={getRenderUrl(tabUrl)}
                title={tab.title || "Web Content"}
                className="w-full h-full border-none bg-white"
                sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-modals allow-downloads"
                allow="accelerometer; camera; encrypted-media; geolocation; gyroscope; microphone; midi; payment; usb"
              />
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div
      className="flex-1 flex h-full w-full bg-[#121316] text-zinc-200 font-manrope overflow-hidden select-none relative"
      style={{
        ["--zen-primary-color" as any]: themeColors[zenTheme].primary,
      }}
    >
      {/* ========================================================================= */}
      {/* 1. ZEN SIGNATURE LEFT VERTICAL TABS SIDEBAR (src/zen/compact-mode/)       */}
      {/* ========================================================================= */}
      <div
        className={cn(
          "bg-[#15161a] border-r border-white/10 flex flex-col justify-between transition-all duration-300 select-none shrink-0 z-20",
          isSidebarCollapsed ? "w-14 items-center" : "w-56"
        )}
      >
        {/* Top: Zen Branding & Collapse Toggle */}
        <div className="p-3 border-b border-white/5 flex items-center justify-between w-full">
          <div
            onClick={() => setShowAboutZen(true)}
            className="flex items-center gap-2 overflow-hidden cursor-pointer group"
            title="About Zen Browser (zen-browser/desktop)"
          >
            {/* Zen Logo Swirl */}
            <div
              className="w-7 h-7 rounded-xl p-0.5 shrink-0 shadow-md transition-transform group-hover:scale-105"
              style={{
                background: `linear-gradient(135deg, ${themeColors[zenTheme].primary}, #818cf8, #c084fc)`,
              }}
            >
              <div className="w-full h-full rounded-[10px] bg-[#121316] flex items-center justify-center">
                <svg
                  viewBox="0 0 100 100"
                  className="w-4 h-4"
                  fill="none"
                  stroke={themeColors[zenTheme].primary}
                  strokeWidth="10"
                >
                  <circle cx="50" cy="50" r="36" strokeDasharray="180 50" strokeLinecap="round" />
                </svg>
              </div>
            </div>
            {!isSidebarCollapsed && (
              <div className="flex flex-col">
                <span className="text-xs font-bold text-white tracking-wide truncate">
                  Zen Browser
                </span>
                <span className="text-[9px] font-mono text-zinc-500">v1.0.1-gecko</span>
              </div>
            )}
          </div>

          <button
            type="button"
            onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
            title={isSidebarCollapsed ? "Expand sidebar" : "Compact Mode (zen-compact-mode)"}
            className="text-zinc-400 hover:text-white p-1 rounded hover:bg-white/10 transition-colors cursor-pointer shrink-0"
          >
            {isSidebarCollapsed ? (
              <PanelLeftOpen className="w-3.5 h-3.5" />
            ) : (
              <PanelLeftClose className="w-3.5 h-3.5" />
            )}
          </button>
        </div>

        {/* Middle: Workspaces & Vertical Tab Stack */}
        <div className="flex-1 overflow-y-auto p-2 space-y-3 w-full">
          {/* Workspaces Selector Strip (ZenWorkspaces.mjs) */}
          <div className="space-y-1">
            {!isSidebarCollapsed && (
              <div className="px-2 text-[9px] uppercase font-bold text-zinc-500 tracking-wider flex items-center justify-between">
                <span>Workspaces</span>
                <span className="text-[9px] text-zinc-400 font-normal">
                  {workspaces.length} active
                </span>
              </div>
            )}

            <div className={cn("grid gap-1", isSidebarCollapsed ? "grid-cols-1" : "grid-cols-3")}>
              {workspaces.map((ws) => {
                const isWsActive = ws.id === activeWorkspaceId;
                return (
                  <button
                    key={ws.id}
                    type="button"
                    onClick={() => setActiveWorkspaceId(ws.id)}
                    title={`Switch to ${ws.name} workspace`}
                    className={cn(
                      "p-1.5 rounded-lg flex items-center gap-1.5 text-xs transition-all cursor-pointer font-medium",
                      isSidebarCollapsed ? "justify-center" : "px-2 py-1",
                      isWsActive
                        ? "bg-white/10 text-white font-semibold border border-white/20 shadow-xs"
                        : "text-zinc-400 hover:text-zinc-200 hover:bg-white/5"
                    )}
                  >
                    <span
                      className="w-2 h-2 rounded-full shrink-0"
                      style={{ backgroundColor: ws.color }}
                    />
                    {!isSidebarCollapsed && (
                      <span className="truncate text-[11px]">{ws.name}</span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Quick Essentials Icons Grid */}
          <div className="space-y-1 pt-1 border-t border-white/5">
            {!isSidebarCollapsed && (
              <div className="px-2 pt-1 flex items-center justify-between text-[9px] uppercase font-bold text-zinc-500 tracking-wider">
                <span>Pinned Essentials</span>
                <button
                  type="button"
                  onClick={handleNewTab}
                  title="New Tab (+)"
                  className="hover:text-white transition-colors cursor-pointer"
                >
                  <Plus className="w-3 h-3" />
                </button>
              </div>
            )}

            <div className={cn("grid gap-1", isSidebarCollapsed ? "grid-cols-1" : "grid-cols-5")}>
              <button
                type="button"
                onClick={() => navigateTo("http://localhost:3000", "EnvOS Live App")}
                title="Localhost:3000 (EnvOS App)"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-cyan-400 transition-colors cursor-pointer"
              >
                <Globe className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => navigateTo("https://rohityerrarapu.me", "Rohit Yerrarapu")}
                title="Rohit Yerrarapu Portfolio"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-amber-400 transition-colors cursor-pointer"
              >
                <span className="text-[10px] font-bold">RY</span>
              </button>
              <button
                type="button"
                onClick={() => navigateTo("hitam erp", "HITAM ERP")}
                title="HITAM ERP Portal"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-emerald-400 transition-colors cursor-pointer"
              >
                <GraduationCap className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => navigateTo("https://chatgpt.com", "ChatGPT")}
                title="ChatGPT (OpenAI)"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-emerald-300 transition-colors cursor-pointer"
              >
                <Bot className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => navigateTo("https://github.com/zen-browser/desktop", "Zen Browser Repo")}
                title="Zen GitHub Repository"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-purple-400 transition-colors cursor-pointer"
              >
                <span className="text-[10px] font-bold">GH</span>
              </button>
            </div>
          </div>

          {/* Current Workspace Tabs List */}
          <div className="space-y-1 pt-1 border-t border-white/5">
            {!isSidebarCollapsed && (
              <div className="px-2 text-[9px] uppercase font-bold text-zinc-500 tracking-wider flex items-center justify-between">
                <span>Tabs ({currentWorkspace.tabs.length})</span>
                <span className="text-[10px] text-zinc-500 font-mono">
                  {currentWorkspace.name}
                </span>
              </div>
            )}

            {currentWorkspace.tabs.map((tab) => {
              const isActive = tab.id === activeTab.id;
              const isSplitActive = isSplitView && tab.id === splitTabId;
              return (
                <div
                  key={tab.id}
                  onClick={() =>
                    updateCurrentWorkspace((ws) => ({ ...ws, activeTabId: tab.id }))
                  }
                  title={tab.title}
                  className={cn(
                    "group relative rounded-xl transition-all cursor-pointer flex items-center",
                    isSidebarCollapsed ? "p-2 justify-center" : "px-2.5 py-1.5 justify-between",
                    isActive
                      ? "bg-cyan-500/15 text-white border border-cyan-500/30 shadow-xs"
                      : isSplitActive
                      ? "bg-purple-500/15 text-purple-200 border border-purple-500/30"
                      : "hover:bg-white/5 text-zinc-400 hover:text-zinc-200"
                  )}
                >
                  <div className="flex items-center gap-2 truncate">
                    {/* Favicon */}
                    {tab.favicon === "localhost" ? (
                      <Globe className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
                    ) : tab.favicon === "zen" ? (
                      <Search className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
                    ) : tab.favicon === "portfolio" ? (
                      <span className="text-[10px] font-bold text-amber-400 shrink-0">RY</span>
                    ) : tab.favicon === "hitam" ? (
                      <GraduationCap className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                    ) : tab.favicon === "chatgpt" ? (
                      <Bot className="w-3.5 h-3.5 text-emerald-300 shrink-0" />
                    ) : tab.favicon === "github" ? (
                      <span className="text-[10px] font-bold text-purple-400 shrink-0">GH</span>
                    ) : (
                      <Globe className="w-3.5 h-3.5 text-zinc-400 shrink-0" />
                    )}

                    {!isSidebarCollapsed && (
                      <span className="text-xs truncate font-medium max-w-[130px]">
                        {tab.title}
                      </span>
                    )}
                  </div>

                  {!isSidebarCollapsed && (
                    <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      {isSplitView && (
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSplitTabId(tab.id);
                          }}
                          title="View in second pane"
                          className="p-0.5 hover:text-purple-300 text-zinc-500 transition-colors cursor-pointer"
                        >
                          <Columns2 className="w-3 h-3" />
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={(e) => handleCloseTab(tab.id, e)}
                        title="Close tab"
                        className="p-0.5 hover:text-rose-400 text-zinc-500 transition-colors cursor-pointer"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom Sidebar Footer: Theme Picker & About Zen */}
        <div className="p-2 border-t border-white/5 flex flex-col gap-1.5 w-full">
          {!isSidebarCollapsed ? (
            <div className="flex items-center justify-between px-1 text-[11px] text-zinc-400">
              <span className="font-mono text-[10px]">Zen Theme</span>
              <div className="flex items-center gap-1.5">
                {(["cyan", "purple", "emerald", "amber"] as const).map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => setZenTheme(t)}
                    title={`Theme: ${t}`}
                    className={cn(
                      "w-3 h-3 rounded-full transition-transform cursor-pointer",
                      zenTheme === t ? "scale-125 ring-2 ring-white/50" : "opacity-60 hover:opacity-100"
                    )}
                    style={{ backgroundColor: themeColors[t].primary }}
                  />
                ))}
              </div>
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setShowAboutZen(true)}
              title="About Zen Browser"
              className="p-2 text-zinc-400 hover:text-white rounded-lg hover:bg-white/5 transition-colors cursor-pointer flex items-center justify-center"
            >
              <Info className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {/* ========================================================================= */}
      {/* 2. MAIN BROWSER STAGE & REAL ZEN CHROME TOOLBAR                           */}
      {/* ========================================================================= */}
      <div className="flex-1 flex flex-col h-full overflow-hidden bg-[#121316]">
        {/* Top Minimalist Floating Omnibox Bar */}
        <div className="h-12 bg-[#17181c] border-b border-white/10 px-4 flex items-center justify-between gap-3 shrink-0">
          {/* History Navigation & Home */}
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={handleBack}
              disabled={!canGoBack}
              title="Go back"
              className={cn(
                "p-1.5 rounded-full transition-colors",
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
              title="Go forward"
              className={cn(
                "p-1.5 rounded-full transition-colors",
                canGoForward
                  ? "hover:bg-white/10 text-zinc-200 hover:text-white cursor-pointer"
                  : "text-zinc-600 cursor-not-allowed"
              )}
            >
              <ArrowRight className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={() => {
                setIsLoading(true);
                setReloadKey((k) => k + 1);
                setTimeout(() => setIsLoading(false), 300);
              }}
              title="Reload page"
              className="p-1.5 rounded-full hover:bg-white/10 text-zinc-300 hover:text-white transition-colors cursor-pointer"
            >
              <RotateCw className={cn("w-4 h-4", isLoading && "animate-spin text-cyan-400")} />
            </button>
            <button
              type="button"
              onClick={() => navigateTo("zen://newtab", "New Tab - Zen")}
              title="Zen Start Page"
              className="p-1.5 rounded-full hover:bg-white/10 text-zinc-300 hover:text-white transition-colors cursor-pointer"
            >
              <Home className="w-4 h-4" />
            </button>
          </div>

          {/* Centered Floating Omnibox Input */}
          <form onSubmit={handleOmniboxSubmit} className="flex-1 max-w-2xl">
            <div className="relative h-8 bg-[#1f2025] hover:bg-[#25262c] focus-within:bg-[#25262c] rounded-full border border-white/10 focus-within:border-cyan-500/60 focus-within:ring-2 focus-within:ring-cyan-500/20 px-3 flex items-center gap-2 transition-all shadow-inner">
              <Shield className="w-3 h-3 text-emerald-400 shrink-0" />
              <input
                type="text"
                value={omniboxInput}
                onChange={(e) => setOmniboxInput(e.target.value)}
                placeholder="Search web (e.g. 'hitam erp', 'chatgpt') or enter URL (e.g. rohityerrarapu.me, localhost:3000)"
                className="flex-1 bg-transparent text-xs text-white placeholder:text-zinc-500 font-mono focus:outline-none"
              />
              <button
                type="button"
                onClick={() => setIsBookmarked(!isBookmarked)}
                className="text-zinc-400 hover:text-yellow-400 p-0.5 transition-colors cursor-pointer"
              >
                <Star className={cn("w-3.5 h-3.5", isBookmarked && "fill-yellow-400 text-yellow-400")} />
              </button>
            </div>
          </form>

          {/* Right Toolbar: Split View, Glance, DevTools, Menu */}
          <div className="flex items-center gap-1.5 relative">
            {/* Split View Toggle Button */}
            <button
              type="button"
              onClick={() => setIsSplitView(!isSplitView)}
              title={isSplitView ? "Exit Split View" : "Split View (zen-split-view)"}
              className={cn(
                "px-2.5 py-1 rounded-lg text-xs font-semibold flex items-center gap-1.5 border transition-all cursor-pointer",
                isSplitView
                  ? "bg-purple-500/20 text-purple-300 border-purple-500/40 shadow-xs"
                  : "bg-white/5 hover:bg-white/10 text-zinc-300 border-white/10"
              )}
            >
              <Columns2 className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{isSplitView ? "Unsplit" : "Split View"}</span>
            </button>

            {/* DevTools Drawer Toggle */}
            <button
              type="button"
              onClick={() => setShowDevTools(!showDevTools)}
              title="Toggle DevTools"
              className={cn(
                "p-1.5 rounded-lg border transition-colors cursor-pointer",
                showDevTools
                  ? "bg-cyan-500/20 text-cyan-300 border-cyan-500/40"
                  : "bg-white/5 hover:bg-white/10 text-zinc-400 hover:text-white border-white/5"
              )}
            >
              <TerminalIcon className="w-3.5 h-3.5" />
            </button>

            {onOpenIde && (
              <button
                type="button"
                onClick={onOpenIde}
                title="Edit in IDE"
                className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-cyan-400 border border-white/5 hover:border-cyan-500/30 transition-all cursor-pointer"
              >
                <Code2 className="w-3.5 h-3.5" />
              </button>
            )}

            {/* Zen Hamburger Menu */}
            <button
              type="button"
              onClick={() => setShowZenMenu(!showZenMenu)}
              title="Zen Browser Menu"
              className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-zinc-300 hover:text-white transition-colors cursor-pointer"
            >
              <Menu className="w-3.5 h-3.5" />
            </button>

            {/* Zen Menu Popover */}
            {showZenMenu && (
              <div
                className="absolute right-0 top-10 w-56 bg-[#1a1b20] border border-white/15 rounded-xl shadow-2xl p-1.5 z-50 text-xs space-y-1"
                onClick={() => setShowZenMenu(false)}
              >
                <div className="px-2.5 py-1 text-[10px] uppercase font-bold text-zinc-500 tracking-wider">
                  Zen Browser Actions
                </div>
                <button
                  type="button"
                  onClick={handleNewTab}
                  className="w-full px-2.5 py-1.5 rounded-lg hover:bg-white/10 text-left flex items-center justify-between text-zinc-200 cursor-pointer"
                >
                  <span>New Tab</span>
                  <span className="text-[10px] text-zinc-500 font-mono">Ctrl+T</span>
                </button>
                <button
                  type="button"
                  onClick={() => setIsSplitView(!isSplitView)}
                  className="w-full px-2.5 py-1.5 rounded-lg hover:bg-white/10 text-left flex items-center justify-between text-zinc-200 cursor-pointer"
                >
                  <span>{isSplitView ? "Exit Split View" : "Toggle Split View"}</span>
                  <span className="text-[10px] text-zinc-500 font-mono">Alt+S</span>
                </button>
                <button
                  type="button"
                  onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
                  className="w-full px-2.5 py-1.5 rounded-lg hover:bg-white/10 text-left flex items-center justify-between text-zinc-200 cursor-pointer"
                >
                  <span>Toggle Compact Mode</span>
                  <span className="text-[10px] text-zinc-500 font-mono">Ctrl+B</span>
                </button>
                <div className="border-t border-white/10 my-1" />
                <button
                  type="button"
                  onClick={() => setShowAboutZen(true)}
                  className="w-full px-2.5 py-1.5 rounded-lg hover:bg-white/10 text-left flex items-center justify-between text-cyan-300 cursor-pointer"
                >
                  <span>About Zen Browser</span>
                  <Info className="w-3 h-3 text-cyan-400" />
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Content Stages: Single View vs Split Dual-Pane View */}
        <div className="flex-1 flex overflow-hidden">
          {/* Primary Pane */}
          <div
            className={cn(
              "h-full overflow-hidden flex flex-col",
              isSplitView ? "w-1/2 border-r border-white/10" : "w-full"
            )}
          >
            {renderPaneContent(activeTab, false)}
          </div>

          {/* Secondary Split Pane */}
          {isSplitView && (
            <div className="h-full w-1/2 overflow-hidden flex flex-col">
              {renderPaneContent(splitTab, true)}
            </div>
          )}
        </div>

        {/* ========================================================================= */}
        {/* 3. DEVELOPER TOOLS DRAWER                                                 */}
        {/* ========================================================================= */}
        {showDevTools && (
          <div className="h-48 bg-[#111215] border-t border-white/15 flex flex-col shrink-0">
            <div className="h-7 bg-[#0b0c0e] px-3 border-b border-white/10 flex items-center justify-between text-[11px] font-mono text-zinc-400">
              <div className="flex items-center gap-4">
                <button
                  type="button"
                  onClick={() => setDevToolsTab("console")}
                  className={cn(
                    "cursor-pointer hover:text-white",
                    devToolsTab === "console" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                  )}
                >
                  Console ({consoleLogs.length})
                </button>
                <button
                  type="button"
                  onClick={() => setDevToolsTab("elements")}
                  className={cn(
                    "cursor-pointer hover:text-white",
                    devToolsTab === "elements" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                  )}
                >
                  Elements
                </button>
                <button
                  type="button"
                  onClick={() => setDevToolsTab("network")}
                  className={cn(
                    "cursor-pointer hover:text-white",
                    devToolsTab === "network" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                  )}
                >
                  Network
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
              {devToolsTab === "elements" && (
                <div className="text-zinc-400 text-xs font-mono p-2 space-y-1">
                  <div>&lt;html lang=&quot;en&quot; data-zen-theme=&quot;{zenTheme}&quot;&gt;</div>
                  <div className="pl-4">&lt;head&gt; &lt;title&gt;{activeTab.title}&lt;/title&gt; &lt;/head&gt;</div>
                  <div className="pl-4">&lt;body class=&quot;zen-browser-gecko-viewport&quot;&gt;</div>
                  <div className="pl-8">&lt;div id=&quot;zen-workspace-root&quot; data-ws=&quot;{activeWorkspaceId}&quot;&gt;...&lt;/div&gt;</div>
                  <div className="pl-4">&lt;/body&gt;</div>
                  <div>&lt;/html&gt;</div>
                </div>
              )}
              {devToolsTab === "network" && (
                <div className="text-xs font-mono space-y-1 p-1">
                  <div className="grid grid-cols-4 text-zinc-500 font-semibold border-b border-white/5 pb-1">
                    <span>Name</span>
                    <span>Status</span>
                    <span>Type</span>
                    <span>Engine</span>
                  </div>
                  <div className="grid grid-cols-4 text-emerald-400 py-0.5">
                    <span className="truncate">{activeTab.url}</span>
                    <span>200 OK</span>
                    <span>document</span>
                    <span>Zen Proxy</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* ========================================================================= */}
      {/* 4. ZEN GLANCE MODAL (src/zen/glance/)                                      */}
      {/* ========================================================================= */}
      {glanceUrl && (
        <div
          className="absolute inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-6 animate-in fade-in duration-200"
          onClick={() => setGlanceUrl(null)}
        >
          <div
            className="w-full max-w-4xl h-[80vh] bg-[#16171b] border border-cyan-500/40 rounded-2xl shadow-2xl overflow-hidden flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Glance Header */}
            <div className="h-10 bg-[#1e1f24] px-4 border-b border-white/10 flex items-center justify-between text-xs text-zinc-300">
              <div className="flex items-center gap-2">
                <span className="p-1 rounded bg-purple-500/20 text-purple-300">
                  <Eye className="w-3.5 h-3.5" />
                </span>
                <span className="font-semibold text-white">Zen Glance</span>
                <span className="text-zinc-500">|</span>
                <span className="font-mono text-zinc-300 truncate max-w-md">{glanceUrl}</span>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    navigateTo(glanceUrl, glanceTitle);
                    setGlanceUrl(null);
                  }}
                  className="px-2.5 py-1 rounded bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs transition-colors cursor-pointer"
                >
                  Promote to Tab
                </button>
                <button
                  type="button"
                  onClick={() => setGlanceUrl(null)}
                  className="p-1 text-zinc-400 hover:text-white rounded hover:bg-white/10 transition-colors cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Glance Proxied Viewport */}
            <div className="flex-1 w-full bg-white relative">
              <iframe
                src={getRenderUrl(glanceUrl)}
                title={glanceTitle}
                className="w-full h-full border-none bg-white"
                sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-modals"
              />
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* 5. ABOUT ZEN BROWSER MODAL (about:zen)                                    */}
      {/* ========================================================================= */}
      {showAboutZen && (
        <div
          className="absolute inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-6 animate-in fade-in duration-200"
          onClick={() => setShowAboutZen(false)}
        >
          <div
            className="w-full max-w-md bg-[#18191e] border border-white/15 rounded-2xl shadow-2xl p-6 text-center space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div
              className="w-16 h-16 rounded-2xl p-0.5 mx-auto shadow-xl"
              style={{
                background: `linear-gradient(135deg, ${themeColors[zenTheme].primary}, #818cf8, #c084fc)`,
              }}
            >
              <div className="w-full h-full rounded-[14px] bg-[#121316] flex items-center justify-center">
                <svg
                  viewBox="0 0 100 100"
                  className="w-9 h-9"
                  fill="none"
                  stroke={themeColors[zenTheme].primary}
                  strokeWidth="8"
                >
                  <circle cx="50" cy="50" r="38" strokeDasharray="180 50" strokeLinecap="round" />
                  <circle cx="50" cy="50" r="22" stroke="white" strokeWidth="7" strokeDasharray="90 30" strokeLinecap="round" />
                </svg>
              </div>
            </div>

            <div>
              <h2 className="text-xl font-bold text-white">Zen Browser for EnvOS</h2>
              <p className="text-xs text-zinc-400 mt-1">
                Integrated from open-source <strong className="text-cyan-400">zen-browser/desktop</strong>
              </p>
            </div>

            <div className="bg-white/5 border border-white/10 rounded-xl p-3 text-left text-xs font-mono space-y-1.5 text-zinc-300">
              <div className="flex justify-between">
                <span className="text-zinc-500">Upstream Repo:</span>
                <a
                  href="https://github.com/zen-browser/desktop"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-cyan-400 hover:underline flex items-center gap-1"
                >
                  zen-browser/desktop <ExternalLink className="w-2.5 h-2.5" />
                </a>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-500">Architecture:</span>
                <span>Gecko &bull; Firefox Fork</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-500">Modules:</span>
                <span>workspaces, split-view, glance, compact-mode</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-500">Web Engine:</span>
                <span className="text-emerald-400">Unrestricted Proxy (/api/browser/proxy)</span>
              </div>
            </div>

            <div className="pt-2 flex justify-center">
              <button
                type="button"
                onClick={() => setShowAboutZen(false)}
                className="px-5 py-2 rounded-xl text-xs font-semibold text-white cursor-pointer transition-all"
                style={{ backgroundColor: themeColors[zenTheme].primary }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
