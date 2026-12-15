import http from "node:http";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { WebSocketServer, WebSocket } from "ws";

const CHROME_PORT = 9222;
const BRIDGE_PORT = 9224;

// Locate Chrome or Edge
function findBrowserExecutable() {
  const candidates = [
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  ];

  for (const c of candidates) {
    if (fs.existsSync(c)) {
      return c;
    }
  }
  return null;
}

const browserExe = findBrowserExecutable();
if (!browserExe) {
  console.error("No compatible Chromium browser found (Chrome or Edge).");
  process.exit(1);
}

console.log(`[Browser Daemon] Using browser executable: ${browserExe}`);

// Temp user data dir for persistent sessions/cookies
const userDataDir = path.join(os.tmpdir(), "envos-real-browser-profile");
if (!fs.existsSync(userDataDir)) {
  fs.mkdirSync(userDataDir, { recursive: true });
}

let chromeProcess = null;
let cdpSocket = null;
let cdpMsgId = 1;
const pendingCdpRequests = new Map();

let currentPageId = null;
let currentUrl = "https://www.webprosindia.com/hitam/";
let currentTitle = "HITAM ERP Portal";
let canGoBack = false;
let canGoForward = false;
let lastFrameData = null;

// Clients connected to EnvOS bridge
const bridgeClients = new Set();

function sendCdp(method, params = {}) {
  return new Promise((resolve, reject) => {
    if (!cdpSocket || cdpSocket.readyState !== WebSocket.OPEN) {
      return reject(new Error("CDP socket not connected"));
    }
    const id = cdpMsgId++;
    pendingCdpRequests.set(id, { resolve, reject });
    cdpSocket.send(JSON.stringify({ id, method, params }));
  });
}

// Start Chrome process
async function launchChrome() {
  // Check if Chrome with remote debugging is already running on port
  try {
    const res = await fetch(`http://127.0.0.1:${CHROME_PORT}/json/version`);
    if (res.ok) {
      console.log(`[Browser Daemon] Reusing existing Chrome instance on port ${CHROME_PORT}`);
      return true;
    }
  } catch {}

  console.log(`[Browser Daemon] Spawning Chrome with remote debugging on port ${CHROME_PORT}...`);

  chromeProcess = spawn(
    browserExe,
    [
      "--headless=new",
      `--remote-debugging-port=${CHROME_PORT}`,
      `--user-data-dir=${userDataDir}`,
      "--window-size=1280,800",
      `--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36`,
      "--no-first-run",
      "--no-default-browser-check",
      "--disable-background-networking",
      "--disable-client-side-phishing-detection",
      "--disable-default-apps",
      "--disable-hang-monitor",
      "--disable-popup-blocking",
      "--disable-prompt-on-repost",
      "--disable-blink-features=AutomationControlled",
      "--enable-features=NetworkService,NetworkServiceInProcess",
      "--lang=en-US,en",
      currentUrl,
    ],
    {
      detached: false,
      stdio: "ignore",
    }
  );

  chromeProcess.on("exit", (code) => {
    console.log(`[Browser Daemon] Chrome process exited with code ${code}`);
    chromeProcess = null;
  });

  // Wait for port to open
  for (let i = 0; i < 30; i++) {
    await new Promise((r) => setTimeout(r, 200));
    try {
      const res = await fetch(`http://127.0.0.1:${CHROME_PORT}/json/version`);
      if (res.ok) {
        console.log(`[Browser Daemon] Chrome CDP is ready!`);
        return true;
      }
    } catch {}
  }
  throw new Error("Timeout waiting for Chrome CDP port to open");
}

// Connect to the active tab via CDP
async function connectToPage() {
  const listRes = await fetch(`http://127.0.0.1:${CHROME_PORT}/json/list`);
  const pages = await listRes.json();

  // Find the web page tab (ignore extensions, hangouts, omnibox popups)
  const pageTab =
    pages.find(
      (p) =>
        p.type === "page" &&
        !p.url.startsWith("chrome-extension://") &&
        !p.url.startsWith("chrome://")
    ) || pages[0];

  if (!pageTab || !pageTab.webSocketDebuggerUrl) {
    throw new Error("No accessible page tab found in Chrome");
  }

  currentPageId = pageTab.id;
  currentUrl = pageTab.url || currentUrl;
  currentTitle = pageTab.title || currentTitle;

  console.log(`[Browser Daemon] Attaching to tab: "${currentTitle}" (${currentUrl})`);

  cdpSocket = new WebSocket(pageTab.webSocketDebuggerUrl);

  cdpSocket.on("open", async () => {
    console.log("[Browser Daemon] CDP WebSocket connection established!");

    try {
      await sendCdp("Page.enable");
      await sendCdp("Runtime.enable");
      await sendCdp("Network.enable");

      // Inject anti-detection stealth script so Google and SSO allow sign-in & normal browsing
      await sendCdp("Page.addScriptToEvaluateOnNewDocument", {
        source: `
          try {
            // 1. Remove navigator.webdriver automation flag
            Object.defineProperty(navigator, 'webdriver', {
              get: () => undefined,
              configurable: true,
            });
            delete Object.getPrototypeOf(navigator).webdriver;
          } catch (e) {}

          try {
            // 2. Mock realistic window.chrome runtime object
            if (!window.chrome) {
              window.chrome = {};
            }
            window.chrome.runtime = {
              id: undefined,
              connect: function() {},
              sendMessage: function() {},
              onMessage: { addListener: function() {}, removeListener: function() {} },
            };
            window.chrome.app = {
              isInstalled: false,
              InstallState: { DISABLED: 'disabled', INSTALLED: 'installed', NOT_INSTALLED: 'not_installed' },
              RunningState: { CANNOT_RUN: 'cannot_run', READY_TO_RUN: 'ready_to_run', RUNNING: 'running' }
            };
            window.chrome.csi = function() {};
            window.chrome.loadTimes = function() {};
          } catch (e) {}

          try {
            // 3. Mock plugins and languages
            const fakePlugins = [
              { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' },
              { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' },
              { name: 'Native Client', filename: 'internal-nacl-plugin', description: '' },
            ];
            Object.defineProperty(navigator, 'plugins', {
              get: () => fakePlugins,
              configurable: true,
            });
            Object.defineProperty(navigator, 'languages', {
              get: () => ['en-US', 'en'],
              configurable: true,
            });
          } catch (e) {}
        `,
      }).catch((e) => console.warn("[Browser Daemon] Stealth script warning:", e?.message));

      // Set viewport
      await sendCdp("Emulation.setDeviceMetricsOverride", {
        width: 1280,
        height: 800,
        deviceScaleFactor: 1,
        mobile: false,
      });

      // Start live screencast (JPEG stream)
      await sendCdp("Page.startScreencast", {
        format: "jpeg",
        quality: 80,
        maxWidth: 1280,
        maxHeight: 800,
        everyNthFrame: 1,
      });

      console.log("[Browser Daemon] Live screencast started!");
    } catch (err) {
      console.error("[Browser Daemon] Error initializing CDP domains:", err);
    }
  });

  cdpSocket.on("message", (raw) => {
    try {
      const msg = JSON.parse(raw.toString());

      // Response to a pending sendCdp
      if (msg.id && pendingCdpRequests.has(msg.id)) {
        const { resolve } = pendingCdpRequests.get(msg.id);
        pendingCdpRequests.delete(msg.id);
        resolve(msg.result);
        return;
      }

      // Screencast frame from Chrome
      if (msg.method === "Page.screencastFrame") {
        const { data, metadata, sessionId } = msg.params;

        // Acknowledge frame to Chrome so it sends the next one
        sendCdp("Page.screencastFrameAck", { sessionId }).catch(() => {});

        lastFrameData = data;

        // Broadcast frame to all connected EnvOS client canvases
        const payload = JSON.stringify({
          type: "frame",
          data,
          metadata,
        });

        for (const client of bridgeClients) {
          if (client.readyState === WebSocket.OPEN) {
            client.send(payload);
          }
        }
      }

      // Frame navigated / URL changed
      if (msg.method === "Page.frameNavigated") {
        if (!msg.params.frame.parentId) {
          // Main frame
          currentUrl = msg.params.frame.url;
          broadcastState();
        }
      }

      if (msg.method === "Page.loadEventFired") {
        // Fetch real document title & history state
        sendCdp("Runtime.evaluate", { expression: "document.title" })
          .then((res) => {
            if (res?.result?.value) {
              currentTitle = res.result.value;
              broadcastState();
            }
          })
          .catch(() => {});

        sendCdp("Page.getNavigationHistory")
          .then((res) => {
            if (res) {
              canGoBack = res.currentIndex > 0;
              canGoForward = res.currentIndex < res.entries.length - 1;
              broadcastState();
            }
          })
          .catch(() => {});
      }
    } catch (err) {
      console.error("[Browser Daemon] Error processing CDP message:", err);
    }
  });

  cdpSocket.on("close", () => {
    console.log("[Browser Daemon] CDP WebSocket closed. Reconnecting in 1s...");
    setTimeout(connectToPage, 1000);
  });

  cdpSocket.on("error", (err) => {
    console.error("[Browser Daemon] CDP WebSocket error:", err.message);
  });
}

function broadcastState() {
  const payload = JSON.stringify({
    type: "state",
    url: currentUrl,
    title: currentTitle,
    canGoBack,
    canGoForward,
  });

  for (const client of bridgeClients) {
    if (client.readyState === WebSocket.OPEN) {
      client.send(payload);
    }
  }
}

// ----------------------------------------------------
// HTTP + WebSocket Bridge Server for EnvOS Web Client
// ----------------------------------------------------
const server = http.createServer((req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") {
    res.writeHead(200);
    res.end();
    return;
  }

  if (req.url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(
      JSON.stringify({
        status: "online",
        browser: path.basename(browserExe),
        url: currentUrl,
        title: currentTitle,
        clients: bridgeClients.size,
      })
    );
    return;
  }

  res.writeHead(404);
  res.end();
});

const wss = new WebSocketServer({ server });

wss.on("connection", (ws) => {
  console.log("[Browser Daemon] EnvOS browser client connected!");
  bridgeClients.add(ws);

  // Send current state and last rendered frame immediately
  ws.send(
    JSON.stringify({
      type: "state",
      url: currentUrl,
      title: currentTitle,
      canGoBack,
      canGoForward,
    })
  );

  if (lastFrameData) {
    ws.send(
      JSON.stringify({
        type: "frame",
        data: lastFrameData,
      })
    );
  }

  ws.on("message", async (raw) => {
    try {
      const msg = JSON.parse(raw.toString());

      if (msg.type === "navigate") {
        let dest = msg.url?.trim() || "";
        if (!dest.startsWith("http://") && !dest.startsWith("https://")) {
          if (dest.includes(".") && !dest.includes(" ")) {
            dest = "https://" + dest;
          } else {
            dest = `https://www.google.com/search?q=${encodeURIComponent(dest)}`;
          }
        }
        console.log(`[Browser Daemon] Navigating to: ${dest}`);
        currentUrl = dest;
        await sendCdp("Page.navigate", { url: dest });
      }

      if (msg.type === "reload") {
        await sendCdp("Page.reload", { ignoreCache: true });
      }

      if (msg.type === "back") {
        await sendCdp("Runtime.evaluate", { expression: "window.history.back()" });
      }

      if (msg.type === "forward") {
        await sendCdp("Runtime.evaluate", { expression: "window.history.forward()" });
      }

      // Mouse Input Dispatch
      if (msg.type === "mouse") {
        const { eventType, x, y, button = "none", clickCount = 1 } = msg;
        await sendCdp("Input.dispatchMouseEvent", {
          type: eventType,
          x: Math.round(x),
          y: Math.round(y),
          button,
          clickCount,
        });
      }

      // Wheel/Scroll Dispatch
      if (msg.type === "wheel") {
        const { x, y, deltaX, deltaY } = msg;
        await sendCdp("Input.dispatchMouseEvent", {
          type: "mouseWheel",
          x: Math.round(x),
          y: Math.round(y),
          deltaX: Math.round(deltaX),
          deltaY: Math.round(deltaY),
        });
      }

      // Keyboard Input Dispatch
      if (msg.type === "key") {
        const { eventType, text, key, code, windowsVirtualKeyCode } = msg;
        if (eventType === "keyDown") {
          await sendCdp("Input.dispatchKeyEvent", {
            type: "rawKeyDown",
            key,
            code,
            windowsVirtualKeyCode,
          });

          // Insert text for printable characters
          if (text && text.length > 0 && key !== "Enter" && key !== "Backspace" && key !== "Tab") {
            await sendCdp("Input.insertText", { text }).catch(() => {});
          } else if (key === "Enter") {
            await sendCdp("Input.dispatchKeyEvent", {
              type: "char",
              text: "\r",
              unmodifiedText: "\r",
            }).catch(() => {});
          }
        } else if (eventType === "keyUp") {
          await sendCdp("Input.dispatchKeyEvent", {
            type: "keyUp",
            key,
            code,
            windowsVirtualKeyCode,
          });
        }
      }
    } catch (err) {
      console.error("[Browser Daemon] Error handling client message:", err.message);
    }
  });

  ws.on("close", () => {
    bridgeClients.delete(ws);
    console.log("[Browser Daemon] EnvOS browser client disconnected");
  });
});

// Start everything
async function start() {
  server.listen(BRIDGE_PORT, "0.0.0.0", () => {
    console.log(
      `[Browser Daemon] Streaming WebSocket bridge listening on ws://localhost:${BRIDGE_PORT}`
    );
  });

  try {
    await launchChrome();
    await connectToPage();
  } catch (err) {
    console.error("[Browser Daemon] Failed to start:", err);
  }
}

start();

// Clean exit handlers
process.on("SIGINT", () => {
  if (chromeProcess) chromeProcess.kill();
  process.exit(0);
});
process.on("SIGTERM", () => {
  if (chromeProcess) chromeProcess.kill();
  process.exit(0);
});

