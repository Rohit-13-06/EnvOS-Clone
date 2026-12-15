"use client";

import React, { useState, useRef, useEffect } from "react";
import {
  Play,
  RotateCcw,
  FileCode,
  FolderTree,
  Folder,
  FolderOpen,
  Plus,
  Trash2,
  Copy,
  Check,
  Globe,
  Terminal as TerminalIcon,
  ChevronDown,
  ChevronRight,
  Code2,
  Sparkles,
  FileText,
  Layers,
  CheckCircle2,
  RefreshCw,
  Cloud,
  Search,
  GitBranch,
  Settings,
  X,
  Maximize2,
  Minimize2,
  Split,
  Box,
  PanelBottom,
  AlertCircle,
  HelpCircle,
  Hash,
  FileJson,
  Download,
  WrapText,
  ExternalLink,
  Pencil,
} from "lucide-react";
import { cn } from "@/lib/utils";

export interface WorkspaceFiles {
  [fileName: string]: string;
}

// Clean, completely fresh starter workspace (zero pre-populated files)
export const INITIAL_WORKSPACE_FILES: WorkspaceFiles = {};

// VS Code Dark+ Syntax Tokenizer
function highlightCode(code: string, fileName: string): string {
  const isPython = fileName.endsWith(".py");
  const isJs = fileName.endsWith(".js") || fileName.endsWith(".ts");
  const isJson = fileName.endsWith(".json");

  const escapeHtml = (str: string) =>
    str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  const lines = code.split("\n");

  const highlightedLines = lines.map((line) => {
    if (!line) return " ";
    const escaped = escapeHtml(line);

    // Comments
    if (isPython) {
      if (escaped.includes("#")) {
        const idx = escaped.indexOf("#");
        const before = escaped.slice(0, idx);
        const comment = escaped.slice(idx);
        return (
          highlightTokens(before, "py") +
          `<span style="color:#6a9955;font-style:italic">${comment}</span>`
        );
      }
      return highlightTokens(escaped, "py");
    }

    if (isJs) {
      if (escaped.includes("//")) {
        const idx = escaped.indexOf("//");
        const before = escaped.slice(0, idx);
        const comment = escaped.slice(idx);
        return (
          highlightTokens(before, "js") +
          `<span style="color:#6a9955;font-style:italic">${comment}</span>`
        );
      }
      return highlightTokens(escaped, "js");
    }

    if (isJson) {
      let res = escaped.replace(
        /(&quot;|")([^"&]+)(&quot;|")\s*:/g,
        `<span style="color:#9cdcfe">"$2"</span>:`
      );
      res = res.replace(
        /:\s*(&quot;|")([^"&]+)(&quot;|")/g,
        `: <span style="color:#ce9178">"$2"</span>`
      );
      res = res.replace(/\b(-?\d+(\.\d+)?)\b/g, `<span style="color:#b5cea8">$1</span>`);
      res = res.replace(/\b(true|false|null)\b/g, `<span style="color:#569cd6">$1</span>`);
      return res;
    }

    return highlightTokens(escaped, "general");
  });

  return highlightedLines.join("\n");
}

function highlightTokens(line: string, lang: string): string {
  // Strings
  let res = line.replace(
    /(&quot;|'|")([^"'\n]*)(&quot;|'|")/g,
    `<span style="color:#ce9178">"$2"</span>`
  );

  if (lang === "py") {
    res = res.replace(
      /\b(def|class|import|from|as|return|if|elif|else|for|while|break|continue|in|is|not|and|or|try|except|finally|raise|with|lambda|yield|pass|async|await|global|nonlocal)\b/g,
      `<span style="color:#c586c0;font-weight:600">$1</span>`
    );
    res = res.replace(
      /\b(print|len|range|str|int|float|list|dict|set|tuple|sum|max|min|abs|round|type|input|open)\b(?=\s*\()/g,
      `<span style="color:#dcdcaa">$1</span>`
    );
    res = res.replace(
      /\b(True|False|None)\b/g,
      `<span style="color:#569cd6;font-weight:600">$1</span>`
    );
  } else if (lang === "js") {
    res = res.replace(
      /\b(const|let|var|function|return|if|else|for|while|switch|case|break|continue|import|export|from|default|class|extends|new|this|typeof|async|await|try|catch|finally)\b/g,
      `<span style="color:#569cd6;font-weight:600">$1</span>`
    );
    res = res.replace(
      /\b(console|log|error|warn|document|window|Math|JSON|Promise|setTimeout|setInterval)\b/g,
      `<span style="color:#4ec9b0">$1</span>`
    );
    res = res.replace(/\b(true|false|null|undefined)\b/g, `<span style="color:#569cd6">$1</span>`);
  }

  res = res.replace(/\b(\d+(\.\d+)?)\b/g, `<span style="color:#b5cea8">$1</span>`);
  return res;
}

interface WorkspaceIdeProps {
  roomCode: string;
  files: WorkspaceFiles;
  onChangeFiles: (files: WorkspaceFiles) => void;
  onRunInSafari?: () => void;
  userName?: string;
  terminalLogs?: string[];
  onTerminalSubmit?: (cmd: string) => void;
  isRunnerConnected?: boolean;
  runnerPing?: number | null;
  canEdit?: boolean;
  isSaving?: boolean;
  lastSaved?: Date | null;
}

export function WorkspaceIde({
  roomCode,
  files,
  onChangeFiles,
  onRunInSafari,
  userName = "envos",
  terminalLogs = [],
  onTerminalSubmit,
  isRunnerConnected = true,
  runnerPing = 3.2,
  canEdit = true,
  isSaving = false,
  lastSaved = null,
}: WorkspaceIdeProps) {
  const fileKeys = Object.keys(files);
  const defaultFile = fileKeys[0] || "";

  // Restore openTabs and activeFile from localStorage if available
  const [activeFile, setActiveFile] = useState<string>(() => {
    if (typeof window !== "undefined") {
      const saved = localStorage.getItem(`envos_active_file_${roomCode.toUpperCase()}`);
      if (saved && files[saved] !== undefined) return saved;
    }
    return defaultFile;
  });

  const [openTabs, setOpenTabs] = useState<string[]>(() => {
    if (typeof window !== "undefined") {
      try {
        const saved = localStorage.getItem(`envos_open_tabs_${roomCode.toUpperCase()}`);
        if (saved) {
          const parsed = JSON.parse(saved);
          if (Array.isArray(parsed) && parsed.length > 0) {
            const valid = parsed.filter((t: string) => files[t] !== undefined);
            if (valid.length > 0) return valid;
          }
        }
      } catch {}
    }
    return defaultFile ? [defaultFile] : [];
  });

  // Persist activeFile & openTabs across browser reloads
  useEffect(() => {
    if (typeof window !== "undefined" && activeFile) {
      localStorage.setItem(`envos_active_file_${roomCode.toUpperCase()}`, activeFile);
    }
  }, [activeFile, roomCode]);

  useEffect(() => {
    if (typeof window !== "undefined") {
      localStorage.setItem(`envos_open_tabs_${roomCode.toUpperCase()}`, JSON.stringify(openTabs));
    }
  }, [openTabs, roomCode]);

  // Sync active file if current file was deleted
  useEffect(() => {
    if (!files[activeFile] && fileKeys.length > 0) {
      setActiveFile(fileKeys[0]);
      if (!openTabs.includes(fileKeys[0])) {
        setOpenTabs([fileKeys[0]]);
      }
    }
  }, [files, activeFile, fileKeys, openTabs]);

  // Sidebar navigation state (Explorer vs Search vs Git)
  const [activeSidebarNav, setActiveSidebarNav] = useState<"explorer" | "search" | "git">("explorer");
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  // Bottom Terminal Panel State
  const [isBottomPanelOpen, setIsBottomPanelOpen] = useState(true);
  const [bottomTab, setBottomTab] = useState<"terminal" | "problems" | "output" | "debug">("terminal");
  const [terminalInputVal, setTerminalInputVal] = useState("");
  const terminalScrollRef = useRef<HTMLDivElement>(null);

  // Code Section Scrolling & Word Wrap State
  const [wordWrap, setWordWrap] = useState(false);

  // New file state
  const [isAddingFile, setIsAddingFile] = useState(false);
  const [newFileName, setNewFileName] = useState("");

  // Inline File Rename State (Triggered on double-click, F2, or Pencil button)
  const [editingFile, setEditingFile] = useState<{
    name: string;
    source: "explorer" | "tab";
  } | null>(null);
  const [renameInputVal, setRenameInputVal] = useState<string>("");
  const renameInputRef = useRef<HTMLInputElement>(null);
  const renameStartTimeRef = useRef<number>(0);
  const [cursorPos, setCursorPos] = useState({ line: 1, col: 1 });
  const [justRan, setJustRan] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  // GitHub Pull / Clone State
  const [showGitCloneModal, setShowGitCloneModal] = useState(false);
  const [gitCloneUrl, setGitCloneUrl] = useState("");
  const [gitCloneBranch, setGitCloneBranch] = useState("");
  const [isCloning, setIsCloning] = useState(false);
  const [cloneError, setCloneError] = useState<string | null>(null);
  const [cloneNotification, setCloneNotification] = useState<string | null>(null);

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const lineNumbersRef = useRef<HTMLDivElement>(null);
  const preRef = useRef<HTMLPreElement>(null);

  const currentContent = files[activeFile] ?? "";

  // Auto-scroll terminal
  useEffect(() => {
    if (terminalScrollRef.current) {
      terminalScrollRef.current.scrollTop = terminalScrollRef.current.scrollHeight;
    }
  }, [terminalLogs]);

  // Synchronize scroll between line numbers gutter, pre highlight layer, and textarea
  const handleScroll = (e: React.UIEvent<HTMLTextAreaElement>) => {
    const { scrollTop, scrollLeft } = e.currentTarget;
    if (lineNumbersRef.current) {
      lineNumbersRef.current.scrollTop = scrollTop;
    }
    if (preRef.current) {
      preRef.current.scrollTop = scrollTop;
      preRef.current.scrollLeft = scrollLeft;
    }
  };

  // Dedicated mouse wheel handler ensuring mouse scrolling always operates reliably
  const handleEditorWheel = (e: React.WheelEvent) => {
    if (textareaRef.current) {
      textareaRef.current.scrollTop += e.deltaY;
      if (e.deltaX) {
        textareaRef.current.scrollLeft += e.deltaX;
      }
    }
  };

  // Cursor position tracking
  const handleTextareaSelect = (e: React.SyntheticEvent<HTMLTextAreaElement>) => {
    const target = e.currentTarget;
    const textBefore = target.value.substring(0, target.selectionStart);
    const lines = textBefore.split("\n");
    setCursorPos({
      line: lines.length,
      col: lines[lines.length - 1].length + 1,
    });
  };

  const handleRunCurrentFile = () => {
    setIsBottomPanelOpen(true);
    setBottomTab("terminal");
    if (activeFile.endsWith(".py")) {
      onTerminalSubmit?.(`python ${activeFile}`);
    } else if (activeFile.endsWith(".js") || activeFile.endsWith(".ts")) {
      onTerminalSubmit?.(`node ${activeFile}`);
    } else {
      triggerRun();
    }
  };

  // Tab key & shortcut interception
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Alt+Z toggles word wrap
    if (e.altKey && (e.key === "z" || e.key === "Z")) {
      e.preventDefault();
      setWordWrap(!wordWrap);
      return;
    }

    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      handleRunCurrentFile();
      return;
    }

    if ((e.metaKey || e.ctrlKey) && (e.key === "s" || e.key === "S")) {
      e.preventDefault();
      setJustRan(true);
      setTimeout(() => setJustRan(false), 1500);
      return;
    }

    if (e.key === "Tab") {
      e.preventDefault();
      const target = e.currentTarget;
      const start = target.selectionStart;
      const end = target.selectionEnd;
      const value = target.value;

      const newValue = value.substring(0, start) + "  " + value.substring(end);
      onChangeFiles({
        ...files,
        [activeFile]: newValue,
      });

      setTimeout(() => {
        target.selectionStart = target.selectionEnd = start + 2;
      }, 0);
    }
  };

  const triggerRun = () => {
    setJustRan(true);
    onRunInSafari?.();
    setTimeout(() => setJustRan(false), 2000);
  };

  const handleSelectFile = (file: string) => {
    setActiveFile(file);
    if (!openTabs.includes(file)) {
      setOpenTabs([...openTabs, file]);
    }
  };

  const handleCloseTab = (fileToClose: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const remaining = openTabs.filter((f) => f !== fileToClose);
    setOpenTabs(remaining);
    if (activeFile === fileToClose && remaining.length > 0) {
      setActiveFile(remaining[0]);
    }
  };

  const handleCreateFile = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = newFileName.trim();
    if (!trimmed) return;
    if (files[trimmed] !== undefined) {
      setActiveFile(trimmed);
      setIsAddingFile(false);
      setNewFileName("");
      return;
    }

    const fileTemplate = trimmed.endsWith(".py")
      ? `# File: ${trimmed}\n\n`
      : trimmed.endsWith(".html")
        ? `<!DOCTYPE html>\n<html>\n<head>\n  <title>${trimmed}</title>\n</head>\n<body>\n  <h1>${trimmed}</h1>\n</body>\n</html>\n`
        : trimmed.endsWith(".json")
          ? `{\n  \n}\n`
          : trimmed.endsWith(".md")
            ? `# ${trimmed}\n\n`
            : `// File: ${trimmed}\n\n`;

    const updated = {
      ...files,
      [trimmed]: fileTemplate,
    };
    onChangeFiles(updated);
    setActiveFile(trimmed);
    if (!openTabs.includes(trimmed)) {
      setOpenTabs([...openTabs, trimmed]);
    }
    setNewFileName("");
    setIsAddingFile(false);
  };

  const handleDeleteFile = (fileToDelete: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const { [fileToDelete]: _, ...rest } = files;
    onChangeFiles(rest);
    const updatedTabs = openTabs.filter((f) => f !== fileToDelete);
    setOpenTabs(updatedTabs);
    if (activeFile === fileToDelete) {
      setActiveFile(Object.keys(rest)[0] || "");
    }
  };

  // ---------------------------------------------------------------------------
  // FILE RENAME HANDLERS (Double-click, F2, or Pencil button triggered)
  // ---------------------------------------------------------------------------
  const handleStartRename = (
    fileName: string,
    source: "explorer" | "tab" = "explorer",
    e?: React.MouseEvent
  ) => {
    if (e) {
      e.stopPropagation();
      e.preventDefault();
    }
    renameStartTimeRef.current = Date.now();
    setEditingFile({ name: fileName, source });
    setRenameInputVal(fileName);
  };

  const handleCommitRename = (oldName: string, overrideVal?: string) => {
    // Ignore blur if triggered within 350ms of entering rename mode (prevents double-click event bleed)
    if (Date.now() - renameStartTimeRef.current < 350) {
      return;
    }

    const valToUse = overrideVal !== undefined ? overrideVal : renameInputVal;
    const trimmed = valToUse.trim();
    if (!trimmed || trimmed === oldName) {
      setEditingFile(null);
      return;
    }

    if (files[trimmed] !== undefined && trimmed !== oldName) {
      // Avoid clobbering existing file
      setEditingFile(null);
      return;
    }

    const content = files[oldName] ?? "";
    const updatedFiles: WorkspaceFiles = {};
    for (const [key, val] of Object.entries(files)) {
      if (key === oldName) {
        updatedFiles[trimmed] = content;
      } else {
        updatedFiles[key] = val;
      }
    }

    onChangeFiles(updatedFiles);

    // Update open tabs
    const nextTabs = openTabs.map((t) => (t === oldName ? trimmed : t));
    setOpenTabs(nextTabs);

    if (activeFile === oldName) {
      setActiveFile(trimmed);
    }

    setEditingFile(null);
  };

  // Autofocus and select filename (without extension) when entering rename mode
  useEffect(() => {
    if (editingFile && renameInputRef.current) {
      const input = renameInputRef.current;
      input.focus();
      const dotIdx = input.value.lastIndexOf(".");
      if (dotIdx > 0) {
        input.setSelectionRange(0, dotIdx);
      } else {
        input.select();
      }
    }
  }, [editingFile]);

  // Global F2 shortcut to rename current active file
  useEffect(() => {
    const handleGlobalKeyDown = (e: KeyboardEvent) => {
      if (e.key === "F2" && activeFile && !editingFile) {
        e.preventDefault();
        handleStartRename(activeFile, "explorer");
      }
    };
    window.addEventListener("keydown", handleGlobalKeyDown);
    return () => window.removeEventListener("keydown", handleGlobalKeyDown);
  }, [activeFile, editingFile]);

  // ---------------------------------------------------------------------------
  // GITHUB PULL / CLONE HANDLER
  // ---------------------------------------------------------------------------
  const handleGitClone = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!gitCloneUrl.trim()) return;

    setIsCloning(true);
    setCloneError(null);

    try {
      const res = await fetch("/api/git/clone", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          repoUrl: gitCloneUrl.trim(),
          branch: gitCloneBranch.trim() || undefined,
        }),
      });

      const data = await res.json();

      if (!res.ok || !data.success) {
        throw new Error(data.error || "Failed to pull repository from GitHub");
      }

      // Replace workspace files with cloned repository files
      onChangeFiles(data.files);

      // Open best starter file
      const clonedKeys = Object.keys(data.files);
      const starterFile =
        clonedKeys.find((k) => k.toLowerCase() === "readme.md") ||
        clonedKeys.find((k) => k.toLowerCase().endsWith(".html")) ||
        clonedKeys[0] ||
        "";

      if (starterFile) {
        setActiveFile(starterFile);
        setOpenTabs([starterFile]);
      }

      setShowGitCloneModal(false);
      setGitCloneUrl("");
      setGitCloneBranch("");
      setCloneNotification(`✓ Successfully pulled ${data.count} files from ${data.repo}`);
      setTimeout(() => setCloneNotification(null), 4000);
    } catch (err: any) {
      setCloneError(err?.message || "Failed to clone repository");
    } finally {
      setIsCloning(false);
    }
  };

  const handleTerminalSubmitInternal = (e: React.FormEvent) => {
    e.preventDefault();
    if (!terminalInputVal.trim()) return;
    onTerminalSubmit?.(terminalInputVal.trim());
    setTerminalInputVal("");
  };

  // Compute line count
  const lineCount = Math.max(1, currentContent.split("\n").length);
  const lineNumbers = Array.from({ length: lineCount }, (_, i) => i + 1);

  // File icon helper
  const getFileIcon = (name: string) => {
    if (name.endsWith(".py")) return <span className="text-blue-400 font-bold text-[11px]">PY</span>;
    if (name.endsWith(".html")) return <span className="text-orange-400 font-bold text-[11px]">HTML</span>;
    if (name.endsWith(".css")) return <Hash className="w-3.5 h-3.5 text-cyan-400 shrink-0" />;
    if (name.endsWith(".js")) return <span className="text-yellow-400 font-bold text-[11px]">JS</span>;
    if (name.endsWith(".ts")) return <span className="text-sky-400 font-bold text-[11px]">TS</span>;
    if (name.endsWith(".json")) return <span className="text-amber-400 font-bold text-[11px]">{`{}`}</span>;
    if (name.endsWith(".md")) return <FileText className="w-3.5 h-3.5 text-purple-400 shrink-0" />;
    return <FileCode className="w-3.5 h-3.5 text-zinc-400 shrink-0" />;
  };

  return (
    <div className="flex-1 min-h-0 flex flex-col h-full overflow-hidden font-manrope bg-[#0b0f19] text-zinc-200 select-none relative">
      {/* ========================================================================= */}
      {/* 1. IDE TOP TITLE BAR & RUN ACTION                                         */}
      {/* ========================================================================= */}
      <div className="h-8 px-3 bg-[#080b12] border-b border-white/10 flex items-center justify-between text-xs text-zinc-400 select-none">
        <div className="flex items-center gap-2">
          <Code2 className="w-4 h-4 text-cyan-400" />
          <span className="font-semibold text-white tracking-tight">EnvOS Code Studio</span>
          <span className="text-[11px] text-zinc-500 font-mono">
            — ws_{roomCode.toLowerCase()} {activeFile ? `(${activeFile})` : "(empty)"}
          </span>
        </div>

        <div className="flex items-center gap-2">
          {cloneNotification && (
            <span className="text-[11px] text-cyan-400 font-semibold flex items-center gap-1 animate-in fade-in">
              <CheckCircle2 className="w-3.5 h-3.5 text-cyan-400" />
              <span>{cloneNotification}</span>
            </span>
          )}

          {justRan && (
            <span className="text-[11px] text-emerald-400 font-semibold flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Ran {activeFile}</span>
            </span>
          )}
        </div>
      </div>

      {/* ========================================================================= */}
      {/* 2. MAIN BODY: ACTIVITY BAR + SIDEBAR + SCROLLABLE EDITOR                  */}
      {/* ========================================================================= */}
      <div className="flex-1 min-h-0 flex overflow-hidden">
        {/* A. FAR LEFT ACTIVITY BAR */}
        <div className="w-11 bg-[#05080f] border-r border-white/10 flex flex-col justify-between items-center py-2 shrink-0">
          <div className="flex flex-col items-center gap-2">
            <button
              type="button"
              onClick={() => {
                if (activeSidebarNav === "explorer") setIsSidebarOpen(!isSidebarOpen);
                else {
                  setActiveSidebarNav("explorer");
                  setIsSidebarOpen(true);
                }
              }}
              className={cn(
                "p-2 rounded-lg transition-colors cursor-pointer relative",
                activeSidebarNav === "explorer" && isSidebarOpen
                  ? "text-cyan-400 bg-white/10"
                  : "text-zinc-500 hover:text-zinc-200 hover:bg-white/5"
              )}
              title="Explorer (Files)"
            >
              <FolderTree className="w-4 h-4" />
              {activeSidebarNav === "explorer" && isSidebarOpen && (
                <div className="absolute left-0 top-1.5 bottom-1.5 w-0.5 bg-cyan-400 rounded-r" />
              )}
            </button>

            <button
              type="button"
              onClick={() => {
                if (activeSidebarNav === "search") setIsSidebarOpen(!isSidebarOpen);
                else {
                  setActiveSidebarNav("search");
                  setIsSidebarOpen(true);
                }
              }}
              className={cn(
                "p-2 rounded-lg transition-colors cursor-pointer relative",
                activeSidebarNav === "search" && isSidebarOpen
                  ? "text-cyan-400 bg-white/10"
                  : "text-zinc-500 hover:text-zinc-200 hover:bg-white/5"
              )}
              title="Search Workspace"
            >
              <Search className="w-4 h-4" />
              {activeSidebarNav === "search" && isSidebarOpen && (
                <div className="absolute left-0 top-1.5 bottom-1.5 w-0.5 bg-cyan-400 rounded-r" />
              )}
            </button>

            <button
              type="button"
              onClick={() => {
                if (activeSidebarNav === "git") setIsSidebarOpen(!isSidebarOpen);
                else {
                  setActiveSidebarNav("git");
                  setIsSidebarOpen(true);
                }
              }}
              className={cn(
                "p-2 rounded-lg transition-colors cursor-pointer relative",
                activeSidebarNav === "git" && isSidebarOpen
                  ? "text-cyan-400 bg-white/10"
                  : "text-zinc-500 hover:text-zinc-200 hover:bg-white/5"
              )}
              title="Source Control (Pull / Clone Git)"
            >
              <GitBranch className="w-4 h-4" />
              {activeSidebarNav === "git" && isSidebarOpen && (
                <div className="absolute left-0 top-1.5 bottom-1.5 w-0.5 bg-cyan-400 rounded-r" />
              )}
            </button>
          </div>

          <div className="flex flex-col items-center gap-1">
            <button
              type="button"
              onClick={() => setIsBottomPanelOpen(!isBottomPanelOpen)}
              className="p-2 text-zinc-500 hover:text-white rounded-lg hover:bg-white/5 cursor-pointer"
              title="Integrated Terminal"
            >
              <TerminalIcon className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* B. COLLAPSIBLE SIDEBAR */}
        {isSidebarOpen && (
          <div className="w-56 bg-[#070a12] border-r border-white/10 flex flex-col justify-between text-xs select-none shrink-0">
            {activeSidebarNav === "explorer" && (
              <div className="flex flex-col h-full overflow-hidden">
                {/* Header */}
                <div className="p-2.5 border-b border-white/10 flex items-center justify-between">
                  <span className="font-bold text-white text-[11px] tracking-wider uppercase">
                    EXPLORER
                  </span>
                  <div className="flex items-center gap-1">
                    <button
                      type="button"
                      onClick={() => setIsAddingFile(true)}
                      className="p-1 rounded hover:bg-white/10 text-zinc-400 hover:text-white transition-colors cursor-pointer"
                      title="New File"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowGitCloneModal(true)}
                      className="p-1 rounded hover:bg-white/10 text-zinc-400 hover:text-white transition-colors cursor-pointer"
                      title="Pull from GitHub"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                {/* Workspace Folder Node */}
                <div className="flex-1 overflow-y-auto p-1.5 space-y-0.5 font-mono text-[11.5px]">
                  <div className="px-1.5 py-1 flex items-center gap-1.5 font-semibold text-zinc-300">
                    <ChevronDown className="w-3.5 h-3.5 text-zinc-400" />
                    <FolderOpen className="w-3.5 h-3.5 text-amber-400" />
                    <span className="text-white truncate">ws_{roomCode.toLowerCase()}</span>
                    <span className="ml-auto text-[10px] text-zinc-500 font-sans">
                      ({fileKeys.length})
                    </span>
                  </div>

                  {/* Inline New File Form */}
                  {isAddingFile && (
                    <form onSubmit={handleCreateFile} className="px-4 py-1">
                      <input
                        autoFocus
                        type="text"
                        value={newFileName}
                        onChange={(e) => setNewFileName(e.target.value)}
                        onBlur={() => {
                          if (!newFileName.trim()) setIsAddingFile(false);
                        }}
                        placeholder="filename.js..."
                        className="w-full px-2 py-0.5 rounded bg-black/60 border border-cyan-500/50 text-white text-xs font-mono focus:outline-none"
                      />
                    </form>
                  )}

                  {/* File List */}
                  {fileKeys.length === 0 ? (
                    <div className="p-4 text-center text-zinc-500 space-y-2">
                      <p className="text-[11px]">No files in workspace.</p>
                      <button
                        type="button"
                        onClick={() => setIsAddingFile(true)}
                        className="text-[11px] text-cyan-400 hover:underline block mx-auto cursor-pointer"
                      >
                        + Create file
                      </button>
                    </div>
                  ) : (
                    <div className="pl-4 space-y-0.5">
                      {fileKeys.map((fileName) => {
                        const isActive = activeFile === fileName;
                        const isEditing = editingFile?.name === fileName && editingFile?.source === "explorer";
                        return (
                          <div
                            key={fileName}
                            onClick={() => !isEditing && handleSelectFile(fileName)}
                            onDoubleClick={(e) => handleStartRename(fileName, "explorer", e)}
                            className={cn(
                              "group px-2 py-1 rounded-md flex items-center justify-between transition-colors cursor-pointer select-none",
                              isActive
                                ? "bg-cyan-500/20 text-cyan-200 border border-cyan-500/30 font-semibold"
                                : "text-zinc-400 hover:bg-white/5 hover:text-zinc-200"
                            )}
                            title={isEditing ? undefined : "Double-click or click pencil to rename"}
                          >
                            <div className="flex items-center gap-2 truncate flex-1 min-w-0 mr-1">
                              {getFileIcon(isEditing ? renameInputVal : fileName)}
                              {isEditing ? (
                                <input
                                  ref={renameInputRef}
                                  type="text"
                                  value={renameInputVal}
                                  onClick={(e) => e.stopPropagation()}
                                  onMouseDown={(e) => e.stopPropagation()}
                                  onMouseUp={(e) => e.stopPropagation()}
                                  onDoubleClick={(e) => e.stopPropagation()}
                                  onChange={(e) => setRenameInputVal(e.target.value)}
                                  onBlur={() => handleCommitRename(fileName)}
                                  onKeyDown={(e) => {
                                    if (e.key === "Enter") {
                                      e.preventDefault();
                                      handleCommitRename(fileName, renameInputVal);
                                    } else if (e.key === "Escape") {
                                      e.preventDefault();
                                      setEditingFile(null);
                                    }
                                  }}
                                  className="w-full px-1.5 py-0.5 rounded bg-black/90 border border-cyan-400 text-white text-xs font-mono focus:outline-none ring-1 ring-cyan-400/50 shadow-sm"
                                />
                              ) : (
                                <span
                                  className="truncate"
                                  onDoubleClick={(e) => handleStartRename(fileName, "explorer", e)}
                                >
                                  {fileName}
                                </span>
                              )}
                            </div>
                            {!isEditing && (
                              <div className="flex items-center gap-0.5 opacity-0 group-hover:opacity-100 shrink-0 transition-opacity">
                                <button
                                  type="button"
                                  onClick={(e) => handleStartRename(fileName, "explorer", e)}
                                  className="p-1 rounded hover:bg-cyan-500/20 hover:text-cyan-300 text-zinc-500 hover:text-white transition-all cursor-pointer"
                                  title="Rename file (or double-click / press F2)"
                                >
                                  <Pencil className="w-3 h-3" />
                                </button>
                                <button
                                  type="button"
                                  onClick={(e) => handleDeleteFile(fileName, e)}
                                  className="p-1 rounded hover:bg-rose-500/20 hover:text-rose-300 text-zinc-500 hover:text-white transition-all cursor-pointer"
                                  title="Delete file"
                                >
                                  <Trash2 className="w-3 h-3" />
                                </button>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>

                {/* Bottom Runtime Pill */}
                <div className="p-2.5 border-t border-white/10 bg-white/[0.01] flex items-center justify-between text-[11px] font-mono">
                  <div className="flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                    <span className="text-emerald-400">Sandbox Runtime</span>
                  </div>
                  <span className="text-zinc-500">Ready</span>
                </div>
              </div>
            )}

            {activeSidebarNav === "search" && (
              <div className="p-3 space-y-3">
                <span className="font-bold text-white text-[11px] tracking-wider uppercase block">
                  SEARCH
                </span>
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search in files..."
                  className="w-full px-2.5 py-1.5 rounded-lg bg-black/40 border border-white/10 text-white text-xs font-mono focus:outline-none focus:border-cyan-500/50"
                />
                <div className="text-[11px] text-zinc-500">
                  {searchQuery
                    ? `Searching for "${searchQuery}" in ${fileKeys.length} files...`
                    : "Type keyword to find in workspace"}
                </div>
              </div>
            )}

            {activeSidebarNav === "git" && (
              <div className="p-3 space-y-4">
                <span className="font-bold text-white text-[11px] tracking-wider uppercase block">
                  SOURCE CONTROL
                </span>

                <div className="p-3 rounded-xl bg-white/[0.03] border border-white/10 space-y-2.5">
                  <div className="flex items-center gap-1.5 text-cyan-300 font-mono text-xs font-semibold">
                    <GitBranch className="w-3.5 h-3.5" />
                    <span>Pull / Clone from GitHub</span>
                  </div>
                  <p className="text-[11px] text-zinc-400 leading-relaxed">
                    Import any public repository directly into your EnvOS workspace.
                  </p>
                  <button
                    type="button"
                    onClick={() => setShowGitCloneModal(true)}
                    className="w-full py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors cursor-pointer shadow-sm"
                  >
                    <Download className="w-3.5 h-3.5" />
                    <span>Pull Repository</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* C. CENTER COLUMN: TABS + SCROLLABLE CODE EDITOR + INTEGRATED TERMINAL */}
        <div className="flex-1 min-h-0 flex flex-col overflow-hidden bg-[#0a0d17]">
          {/* Editor Tabs */}
          <div className="h-9 bg-[#060810] border-b border-white/10 flex items-center justify-between px-1 overflow-x-auto text-xs shrink-0">
            <div className="flex items-center gap-0.5 h-full overflow-x-auto">
              {openTabs.map((tab) => {
                const isActive = activeFile === tab;
                const isEditing = editingFile?.name === tab && editingFile?.source === "tab";
                return (
                  <div
                    key={`tab-${tab}`}
                    onClick={() => !isEditing && setActiveFile(tab)}
                    onDoubleClick={(e) => handleStartRename(tab, "tab", e)}
                    className={cn(
                      "h-full px-3 flex items-center gap-2 border-r border-white/5 cursor-pointer transition-colors text-xs font-mono select-none group",
                      isActive
                        ? "bg-[#0b0f19] text-white border-t-2 border-t-cyan-400 font-medium"
                        : "text-zinc-500 hover:text-zinc-300 hover:bg-white/[0.02]"
                    )}
                    title={isEditing ? undefined : "Double-click to rename tab"}
                  >
                    {getFileIcon(isEditing ? renameInputVal : tab)}
                    {isEditing ? (
                      <input
                        ref={renameInputRef}
                        type="text"
                        value={renameInputVal}
                        onClick={(e) => e.stopPropagation()}
                        onMouseDown={(e) => e.stopPropagation()}
                        onMouseUp={(e) => e.stopPropagation()}
                        onDoubleClick={(e) => e.stopPropagation()}
                        onChange={(e) => setRenameInputVal(e.target.value)}
                        onBlur={() => handleCommitRename(tab)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter") {
                            e.preventDefault();
                            handleCommitRename(tab, renameInputVal);
                          } else if (e.key === "Escape") {
                            e.preventDefault();
                            setEditingFile(null);
                          }
                        }}
                        className="px-1.5 py-0.5 rounded bg-black/90 border border-cyan-400 text-white text-xs font-mono focus:outline-none ring-1 ring-cyan-400/50 max-w-[130px]"
                      />
                    ) : (
                      <span onDoubleClick={(e) => handleStartRename(tab, "tab", e)}>{tab}</span>
                    )}
                    <button
                      type="button"
                      onClick={(e) => handleCloseTab(tab, e)}
                      className="ml-1 text-zinc-500 hover:text-white rounded-full p-0.5 opacity-60 group-hover:opacity-100 cursor-pointer"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                );
              })}
            </div>

            {/* Editor Action Icons */}
            <div className="flex items-center gap-2 pr-2 shrink-0">
              {/* Word Wrap Toggle (Alt+Z) */}
              <button
                type="button"
                onClick={() => setWordWrap(!wordWrap)}
                className={cn(
                  "p-1 px-2 rounded flex items-center gap-1 text-[11px] font-mono transition-colors cursor-pointer border",
                  wordWrap
                    ? "bg-cyan-500/15 text-cyan-300 border-cyan-500/30"
                    : "bg-white/5 text-zinc-400 border-white/5 hover:text-white"
                )}
                title="Toggle Word Wrap (Alt+Z)"
              >
                <WrapText className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">{wordWrap ? "Wrap: ON" : "Wrap: OFF"}</span>
              </button>

              {activeFile && (
                <button
                  type="button"
                  onClick={handleRunCurrentFile}
                  className="p-1 px-2 text-emerald-400 hover:text-emerald-300 hover:bg-emerald-500/10 rounded flex items-center gap-1.5 transition-colors cursor-pointer border border-emerald-500/20"
                  title={`Run ${activeFile} in Terminal (Ctrl+Enter)`}
                >
                  <Play className="w-3.5 h-3.5 fill-emerald-400" />
                  <span className="text-[11px] font-semibold text-emerald-300 hidden sm:inline">
                    {activeFile.endsWith(".py")
                      ? "Run Python"
                      : activeFile.endsWith(".js")
                        ? "Run Node"
                        : "Preview"}
                  </span>
                </button>
              )}

              <button
                type="button"
                onClick={() => setIsBottomPanelOpen(!isBottomPanelOpen)}
                className={cn(
                  "p-1 rounded cursor-pointer transition-colors",
                  isBottomPanelOpen
                    ? "text-cyan-400 bg-cyan-500/10 hover:bg-cyan-500/20"
                    : "text-zinc-400 hover:text-white hover:bg-white/10"
                )}
                title="Toggle Terminal Panel"
              >
                <PanelBottom className="w-3.5 h-3.5" />
              </button>

              {isSaving ? (
                <span className="text-amber-400 flex items-center gap-1 text-[11px] font-mono">
                  <RefreshCw className="w-3 h-3 animate-spin" />
                  <span>Saving...</span>
                </span>
              ) : (
                <span className="text-emerald-400/80 flex items-center gap-1 text-[11px] font-mono">
                  <Cloud className="w-3 h-3 text-emerald-400" />
                  <span>Synced</span>
                </span>
              )}
            </div>
          </div>

          {/* Breadcrumb Bar */}
          {activeFile && (
            <div className="h-6 px-3 bg-[#181818] border-b border-[#2d2d2d] flex items-center gap-1.5 text-[11px] font-mono text-zinc-500 select-none shrink-0">
              <Folder className="w-3 h-3 text-cyan-400" />
              <span className="text-zinc-400">ws_{roomCode.toLowerCase()}</span>
              <span>&gt;</span>
              {getFileIcon(activeFile)}
              <span className="text-zinc-200 font-semibold">{activeFile}</span>
            </div>
          )}

          {/* =================================================================== */}
          {/* FULLY SCROLLABLE CODE EDITOR VIEWPORT                               */}
          {/* =================================================================== */}
          <div
            className="flex-1 min-h-0 flex overflow-hidden relative bg-[#1e1e1e] text-xs font-mono"
            onWheel={handleEditorWheel}
          >
            {activeFile ? (
              <>
                {/* Line Numbers Gutter */}
                <div
                  ref={lineNumbersRef}
                  onWheel={handleEditorWheel}
                  className="w-12 py-3 bg-[#1e1e1e] border-r border-[#333333] text-[#858585] text-right pr-3 select-none overflow-hidden font-mono text-[12px] leading-6 shrink-0"
                  style={{ paddingBottom: "50vh" }}
                >
                  {lineNumbers.map((num) => (
                    <div
                      key={`line-${num}`}
                      onClick={() => {
                        if (!textareaRef.current) return;
                        const lines = currentContent.split("\n");
                        let charIdx = 0;
                        for (let i = 0; i < num - 1 && i < lines.length; i++) {
                          charIdx += lines[i].length + 1;
                        }
                        textareaRef.current.focus();
                        textareaRef.current.setSelectionRange(charIdx, charIdx);
                        setCursorPos({ line: num, col: 1 });
                      }}
                      className={cn(
                        "cursor-pointer hover:text-zinc-200 transition-colors",
                        num === cursorPos.line ? "text-[#c6c6c6] font-bold" : ""
                      )}
                    >
                      {num}
                    </div>
                  ))}
                </div>

                {/* Code Textarea & Syntax Overlay (Scrollable Container) */}
                <div
                  className="flex-1 min-h-0 relative w-full overflow-hidden"
                  onWheel={handleEditorWheel}
                >
                  {/* Syntax Highlighting Layer */}
                  <pre
                    ref={preRef}
                    aria-hidden="true"
                    className={cn(
                      "pointer-events-none absolute inset-0 p-3 pr-4 m-0 font-mono text-[12.5px] leading-6 overflow-hidden text-[#d4d4d4] select-none",
                      wordWrap ? "whitespace-pre-wrap break-all" : "whitespace-pre"
                    )}
                    dangerouslySetInnerHTML={{
                      __html: highlightCode(currentContent, activeFile),
                    }}
                    style={{
                      fontFamily: "var(--font-mono, 'Consolas', 'Courier New', monospace)",
                      tabSize: 2,
                      paddingBottom: "50vh",
                    }}
                  />

                  {/* Fully Scrollable Interactive Code Textarea */}
                  <textarea
                    ref={textareaRef}
                    disabled={!canEdit}
                    value={currentContent}
                    onChange={(e) => {
                      onChangeFiles({
                        ...files,
                        [activeFile]: e.target.value,
                      });
                    }}
                    onScroll={handleScroll}
                    onWheel={handleEditorWheel}
                    onSelect={handleTextareaSelect}
                    onKeyUp={handleTextareaSelect}
                    onClick={handleTextareaSelect}
                    onKeyDown={handleKeyDown}
                    spellCheck={false}
                    autoCapitalize="off"
                    autoComplete="off"
                    autoCorrect="off"
                    className={cn(
                      "absolute inset-0 w-full h-full p-3 pr-4 bg-transparent text-transparent caret-white font-mono text-[12.5px] leading-6 resize-none focus:outline-none selection:bg-[#264f78]/60 z-10 ide-editor-scrollbar select-text",
                      wordWrap
                        ? "whitespace-pre-wrap break-all overflow-y-scroll overflow-x-hidden"
                        : "whitespace-pre overflow-y-scroll overflow-x-auto"
                    )}
                    style={{
                      fontFamily: "var(--font-mono, 'Consolas', 'Courier New', monospace)",
                      tabSize: 2,
                      paddingBottom: "50vh",
                    }}
                    placeholder={
                      activeFile.endsWith(".py")
                        ? "# Write Python code here..."
                        : "// Write code here..."
                    }
                  />
                </div>
              </>
            ) : (
              /* Empty Workspace State */
              <div className="flex-1 flex flex-col items-center justify-center p-8 text-center space-y-4">
                <div className="w-12 h-12 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center text-zinc-400">
                  <Code2 className="w-6 h-6 text-cyan-400" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-white">Empty Workspace</h3>
                  <p className="text-xs text-zinc-400 max-w-sm mt-1">
                    No files open. Create a new file or pull an open-source repository from GitHub.
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <button
                    type="button"
                    onClick={() => setIsAddingFile(true)}
                    className="px-3.5 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center gap-1.5 transition-colors cursor-pointer"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Create File</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowGitCloneModal(true)}
                    className="px-3.5 py-1.5 rounded-lg bg-white/10 hover:bg-white/15 text-zinc-200 text-xs font-medium border border-white/10 flex items-center gap-1.5 transition-colors cursor-pointer"
                  >
                    <Download className="w-3.5 h-3.5 text-cyan-400" />
                    <span>Pull from GitHub</span>
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* ===================================================================== */}
          {/* D. INTEGRATED BOTTOM PANEL (TERMINAL / PROBLEMS / OUTPUT)            */}
          {/* ===================================================================== */}
          {isBottomPanelOpen && (
            <div className="h-44 bg-[#080b13] border-t border-white/10 flex flex-col shrink-0">
              {/* Terminal Tabs */}
              <div className="h-7 bg-[#05080f] px-3 border-b border-white/10 flex items-center justify-between text-[11px] font-mono text-zinc-400 select-none">
                <div className="flex items-center gap-4">
                  <button
                    type="button"
                    onClick={() => setBottomTab("terminal")}
                    className={cn(
                      "cursor-pointer hover:text-white flex items-center gap-1.5",
                      bottomTab === "terminal" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                    )}
                  >
                    <TerminalIcon className="w-3 h-3" />
                    <span>Terminal</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => setBottomTab("output")}
                    className={cn(
                      "cursor-pointer hover:text-white",
                      bottomTab === "output" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                    )}
                  >
                    Output
                  </button>

                  <button
                    type="button"
                    onClick={() => setBottomTab("problems")}
                    className={cn(
                      "cursor-pointer hover:text-white",
                      bottomTab === "problems" ? "text-cyan-400 font-bold border-b border-cyan-400" : ""
                    )}
                  >
                    Problems (0)
                  </button>
                </div>

                <div className="flex items-center gap-2 text-zinc-500">
                  <span className="text-[10px]">bash &bull; in-browser runtime</span>
                  <button
                    type="button"
                    onClick={() => setIsBottomPanelOpen(false)}
                    className="hover:text-white cursor-pointer ml-2"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              </div>

              {/* Terminal Logs & Interactive Prompt */}
              <div
                ref={terminalScrollRef}
                className="flex-1 overflow-y-auto p-2 font-mono text-xs space-y-1 bg-[#05080f]"
              >
                <div className="text-cyan-400 text-[11px]">
                  [EnvOS Sandbox ws_{roomCode.toLowerCase()}] Ready.
                </div>
                <div className="text-zinc-500 text-[11px]">
                  Run commands like 'python &lt;file&gt;', 'node &lt;file&gt;', 'ls', or click 'Run File' above.
                </div>

                {terminalLogs.map((log, idx) => (
                  <div key={idx} className="text-zinc-300 whitespace-pre-wrap leading-relaxed">
                    {log}
                  </div>
                ))}

                {/* Input Prompt */}
                <form onSubmit={handleTerminalSubmitInternal} className="flex items-center gap-2 pt-1">
                  <span className="text-cyan-400 font-bold text-[11px] select-none">
                    {userName}@sandbox:~/workspaces/ws_{roomCode.toLowerCase()}$
                  </span>
                  <input
                    type="text"
                    value={terminalInputVal}
                    onChange={(e) => setTerminalInputVal(e.target.value)}
                    placeholder="Type command..."
                    className="flex-1 bg-transparent text-white font-mono text-xs focus:outline-none placeholder:text-zinc-600"
                  />
                </form>
              </div>
            </div>
          )}

          {/* ===================================================================== */}
          {/* E. STATUS BAR (Line / Col / UTF-8 / Format)                           */}
          {/* ===================================================================== */}
          <div className="h-5 bg-[#007acc] text-white px-2 flex items-center justify-between text-[10px] font-mono select-none shrink-0">
            <div className="flex items-center gap-3">
              <span className="flex items-center gap-1 font-semibold">
                <GitBranch className="w-3 h-3" />
                <span>main</span>
              </span>
              <span>&bull;</span>
              <span>
                Ln {cursorPos.line}, Col {cursorPos.col}
              </span>
              <span>&bull;</span>
              <span>{wordWrap ? "Word Wrap: ON" : "Word Wrap: OFF"}</span>
            </div>

            <div className="flex items-center gap-3">
              <span>UTF-8</span>
              <span>
                {activeFile.endsWith(".py")
                  ? "Python"
                  : activeFile.endsWith(".js")
                    ? "JavaScript"
                    : activeFile.endsWith(".html")
                      ? "HTML"
                      : activeFile.endsWith(".css")
                        ? "CSS"
                        : "Plain Text"}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ========================================================================= */}
      {/* 3. GITHUB REPOSITORY PULL / CLONE MODAL                                   */}
      {/* ========================================================================= */}
      {showGitCloneModal && (
        <div
          className="absolute inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-150"
          onClick={() => !isCloning && setShowGitCloneModal(false)}
        >
          <div
            className="w-full max-w-md bg-[#111624] border border-white/15 rounded-2xl shadow-2xl p-6 space-y-4 text-left"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
                  <Download className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white">Pull from GitHub</h3>
                  <p className="text-[11px] text-zinc-400">Clone open-source repository into workspace</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowGitCloneModal(false)}
                disabled={isCloning}
                className="text-zinc-500 hover:text-white p-1 rounded cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleGitClone} className="space-y-3">
              <div>
                <label className="text-[11px] font-semibold text-zinc-300 block mb-1">
                  Repository URL or Name:
                </label>
                <input
                  type="text"
                  autoFocus
                  required
                  value={gitCloneUrl}
                  onChange={(e) => setGitCloneUrl(e.target.value)}
                  placeholder="e.g. facebook/react or https://github.com/owner/repo"
                  className="w-full px-3 py-2 rounded-xl bg-black/50 border border-white/15 focus:border-cyan-500/60 text-white text-xs font-mono focus:outline-none"
                />
              </div>

              <div>
                <label className="text-[11px] font-semibold text-zinc-400 block mb-1">
                  Branch (optional, defaults to main/master):
                </label>
                <input
                  type="text"
                  value={gitCloneBranch}
                  onChange={(e) => setGitCloneBranch(e.target.value)}
                  placeholder="main"
                  className="w-full px-3 py-1.5 rounded-xl bg-black/50 border border-white/15 focus:border-cyan-500/60 text-white text-xs font-mono focus:outline-none"
                />
              </div>

              {/* Quick Preset Chips */}
              <div>
                <span className="text-[10px] text-zinc-500 block mb-1.5">Try sample repositories:</span>
                <div className="flex flex-wrap gap-1.5">
                  <button
                    type="button"
                    onClick={() => {
                      setGitCloneUrl("octocat/Hello-World");
                      setGitCloneBranch("master");
                    }}
                    className="px-2 py-0.5 rounded bg-white/5 hover:bg-white/10 text-cyan-300 text-[10px] font-mono border border-white/5 cursor-pointer"
                  >
                    octocat/Hello-World
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setGitCloneUrl("xyloblonk/lightweight-browser");
                      setGitCloneBranch("main");
                    }}
                    className="px-2 py-0.5 rounded bg-white/5 hover:bg-white/10 text-cyan-300 text-[10px] font-mono border border-white/5 cursor-pointer"
                  >
                    xyloblonk/lightweight-browser
                  </button>
                </div>
              </div>

              {cloneError && (
                <div className="p-2.5 rounded-lg bg-rose-950/40 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                  <span>{cloneError}</span>
                </div>
              )}

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowGitCloneModal(false)}
                  disabled={isCloning}
                  className="px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-zinc-300 text-xs font-medium cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isCloning || !gitCloneUrl.trim()}
                  className="px-4 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-xs font-semibold flex items-center gap-1.5 transition-colors cursor-pointer shadow-md"
                >
                  {isCloning ? (
                    <>
                      <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                      <span>Pulling Repository...</span>
                    </>
                  ) : (
                    <>
                      <Download className="w-3.5 h-3.5" />
                      <span>Pull Repository</span>
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
