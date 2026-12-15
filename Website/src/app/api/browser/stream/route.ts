import { NextRequest, NextResponse } from "next/server";
import { spawn } from "node:child_process";
import path from "node:path";

const HEALTH_URL = "http://127.0.0.1:9224/health";
const WS_URL = "ws://localhost:9224";

async function isDaemonRunning(): Promise<boolean> {
  try {
    const res = await fetch(HEALTH_URL, { signal: AbortSignal.timeout(600) });
    return res.ok;
  } catch {
    return false;
  }
}

export async function GET(req: NextRequest) {
  const isRunning = await isDaemonRunning();

  if (isRunning) {
    try {
      const res = await fetch(HEALTH_URL);
      const info = await res.json();
      return NextResponse.json({
        status: "ready",
        wsUrl: WS_URL,
        ...info,
      });
    } catch {
      return NextResponse.json({
        status: "ready",
        wsUrl: WS_URL,
      });
    }
  }

  // Not running, launch the browser stream daemon
  try {
    const scriptPath = path.join(process.cwd(), "scripts", "browser-stream-daemon.mjs");
    const child = spawn(process.execPath, [scriptPath], {
      detached: true,
      stdio: "ignore",
    });
    child.unref();

    // Poll until ready (up to 4 seconds)
    for (let i = 0; i < 20; i++) {
      await new Promise((r) => setTimeout(r, 200));
      if (await isDaemonRunning()) {
        const res = await fetch(HEALTH_URL);
        const info = await res.json();
        return NextResponse.json({
          status: "ready",
          wsUrl: WS_URL,
          ...info,
        });
      }
    }

    return NextResponse.json(
      { status: "starting", wsUrl: WS_URL, message: "Browser daemon is initializing..." },
      { status: 202 }
    );
  } catch (err: any) {
    return NextResponse.json(
      { status: "error", error: err?.message || "Failed to start browser daemon" },
      { status: 500 }
    );
  }
}
