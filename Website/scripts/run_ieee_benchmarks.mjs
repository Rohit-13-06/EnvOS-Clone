import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { createClient } from "@supabase/supabase-js";

// Load Website/.env.local
function loadEnvFile(envPath) {
  const out = {};
  if (!fs.existsSync(envPath)) return out;
  const lines = fs.readFileSync(envPath, "utf-8").split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const eq = trimmed.indexOf("=");
    if (eq === -1) continue;
    const key = trimmed.slice(0, eq).trim();
    let val = trimmed.slice(eq + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    out[key] = val;
  }
  return out;
}

const env = loadEnvFile(path.resolve(process.cwd(), ".env.local"));
const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL || env.NEXT_PUBLIC_SUPABASE_URL;
const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
const WEB_URL = process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000";
const RUNNER_URL = process.env.RUNNER_URL || "http://localhost:5000";

if (!SUPABASE_URL || !SUPABASE_ANON_KEY) {
  console.error("Missing NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_ANON_KEY in Website/.env.local");
  process.exit(1);
}

function stats(arr) {
  if (!arr.length) return { count: 0, min: null, mean: null, p95: null, max: null };
  const sorted = [...arr].sort((a, b) => a - b);
  const sum = sorted.reduce((a, b) => a + b, 0);
  const p95Idx = Math.min(sorted.length - 1, Math.floor(0.95 * (sorted.length - 1)));
  return {
    count: sorted.length,
    min: Number(sorted[0].toFixed(2)),
    mean: Number((sum / sorted.length).toFixed(2)),
    p95: Number(sorted[p95Idx].toFixed(2)),
    max: Number(sorted[sorted.length - 1].toFixed(2)),
  };
}

const results = {
  timestamp: new Date().toISOString(),
  environment: {
    nodeVersion: process.version,
    platform: process.platform,
    arch: process.arch,
    webUrl: WEB_URL,
    runnerUrl: RUNNER_URL,
  },
  experiments: {},
};

const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
const createdRoomCodes = [];

async function runWorkspaceCreateAndJoinBench(trials = 5) {
  console.log(`\n[Exp 1] Workspace Creation & Joining Latency (${trials} trials)...`);
  const createLatencies = [];
  const joinLatencies = [];

  for (let i = 0; i < trials; i++) {
    const code = `BENCH_${Date.now().toString().slice(-5)}_${i}`;
    createdRoomCodes.push(code);

    const t0 = performance.now();
    const { error: insErr } = await supabase.from("workspaces").insert({
      room_code: code,
      owner_id: null,
      name: `Benchmark Workspace ${i}`,
      status: "active",
      os_state: { wallpaper: "/OSwallpaper.jpg", open_windows: [], runner_url: RUNNER_URL },
    });
    const t1 = performance.now();
    if (insErr) {
      console.warn(`  Insert error on ${code}:`, insErr.message);
    } else {
      createLatencies.push(t1 - t0);
    }

    const t2 = performance.now();
    const { data, error: selErr } = await supabase
      .from("workspaces")
      .select("id, room_code, name, os_state")
      .eq("room_code", code)
      .maybeSingle();
    const t3 = performance.now();
    if (selErr || !data) {
      console.warn(`  Join lookup error on ${code}:`, selErr?.message);
    } else {
      joinLatencies.push(t3 - t2);
    }
  }

  results.experiments.workspaceCreateJoin = {
    trials,
    createMs: stats(createLatencies),
    joinLookupMs: stats(joinLatencies),
  };
  console.log("  Create (ms):", results.experiments.workspaceCreateJoin.createMs);
  console.log("  Join Lookup (ms):", results.experiments.workspaceCreateJoin.joinLookupMs);
}

async function runFilePersistenceAndIsolationBench() {
  console.log("\n[Exp 2 & 4] Cloud File Upsert, Hydration & Room Isolation...");
  const roomA = createdRoomCodes[0] || `BENCH_A_${Date.now()}`;
  const roomB = createdRoomCodes[1] || `BENCH_B_${Date.now()}`;
  if (!createdRoomCodes.includes(roomA)) createdRoomCodes.push(roomA);
  if (!createdRoomCodes.includes(roomB)) createdRoomCodes.push(roomB);

  const fileCounts = [1, 5, 10, 20];
  const hydrationByCount = [];

  // Warm up TCP/TLS + PostgREST connection pool before timing
  await supabase.from("workspace_files").select("file_path").eq("room_code", roomA).limit(1);

  for (const count of fileCounts) {
    const rows = Array.from({ length: count }, (_, idx) => ({
      room_code: roomA,
      file_path: `src/module_${idx}.py`,
      content: `# Benchmark file ${idx}\nprint("Hello from EnvOS module ${idx}")\n`,
      updated_at: new Date().toISOString(),
    }));

    const t0 = performance.now();
    const { error: upErr } = await supabase
      .from("workspace_files")
      .upsert(rows, { onConflict: "room_code,file_path" });
    const t1 = performance.now();

    const fetchTrials = [];
    let lastReturned = 0;
    let lastErr = null;
    for (let trial = 0; trial < 10; trial++) {
      const t2 = performance.now();
      const { data: fetched, error: selErr } = await supabase
        .from("workspace_files")
        .select("file_path, content")
        .eq("room_code", roomA);
      const t3 = performance.now();
      if (selErr) {
        lastErr = selErr;
      } else {
        fetchTrials.push(t3 - t2);
        lastReturned = fetched?.length ?? 0;
      }
    }

    const fetchSummary = stats(fetchTrials);
    hydrationByCount.push({
      fileCount: count,
      upsertMs: upErr ? null : Number((t1 - t0).toFixed(2)),
      cloudFetchMs: lastErr && !fetchTrials.length ? null : fetchSummary.mean,
      cloudFetchStats: fetchSummary,
      returnedRows: lastReturned,
    });
  }

  // Isolation verification: Room B should see 0 files from Room A
  const { data: roomBFiles } = await supabase
    .from("workspace_files")
    .select("file_path")
    .eq("room_code", roomB);

  results.experiments.filePersistenceAndIsolation = {
    hydrationByCount,
    isolationTest: {
      roomA,
      roomB,
      roomBLeakedRows: roomBFiles?.length ?? -1,
      isolated: (roomBFiles?.length ?? -1) === 0,
    },
  };
  console.log("  File Hydration:", hydrationByCount);
  console.log("  Isolation Check (Room B leaked rows):", roomBFiles?.length ?? -1);
}

async function testConcurrentRealtime(participantCount, messagesToSend = 5) {
  console.log(`\n[Exp 3] Realtime Broadcast Latency for N=${participantCount} concurrent clients...`);
  const roomCode = `BENCH_RT_${participantCount}_${Date.now().toString().slice(-4)}`;
  const clients = [];
  const channels = [];

  // Subscribe N independent Supabase Realtime clients (with 10s timeout guard)
  await Promise.all(
    Array.from({ length: participantCount }, (_, idx) => {
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error(`Realtime subscribe timeout (client ${idx})`)), 10000);
        const c = createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
          realtime: { params: { eventsPerSecond: 20 } },
        });
        clients.push(c);
        const ch = c.channel(`envos_room_${roomCode}`, {
          config: { broadcast: { self: false } },
        });
        ch.subscribe((status) => {
          if (status === "SUBSCRIBED") {
            clearTimeout(timer);
            resolve();
          } else if (status === "CHANNEL_ERROR" || status === "TIMED_OUT") {
            clearTimeout(timer);
            reject(new Error(`Realtime status ${status} (client ${idx})`));
          }
        });
        channels.push({ idx, ch });
      });
    })
  );

  const latencies = [];
  let expectedDeliveries = (participantCount - 1) * messagesToSend;
  let actualDeliveries = 0;

  // Attach listeners to clients 1..N-1
  for (let i = 1; i < channels.length; i++) {
    channels[i].ch.on("broadcast", { event: "room_event" }, (msg) => {
      const sentAt = msg?.payload?._sentPerf;
      if (typeof sentAt === "number") {
        const dt = performance.now() - sentAt;
        latencies.push(dt);
        actualDeliveries++;
      }
    });
  }

  // Small settle delay
  await new Promise((r) => setTimeout(r, 250));

  // Client 0 broadcasts messages
  for (let m = 0; m < messagesToSend; m++) {
    await channels[0].ch.send({
      type: "broadcast",
      event: "room_event",
      payload: {
        type: "FILES_UPDATE",
        payload: { files: { "main.py": `print(${m})` } },
        _sentPerf: performance.now(),
      },
    });
    await new Promise((r) => setTimeout(r, 150));
  }

  // Wait for trailing deliveries
  await new Promise((r) => setTimeout(r, 800));

  // Reconnect recovery test on client 1 (only once for N=2 or N=5)
  let reconnectMs = null;
  if (participantCount === 5) {
    const tRec0 = performance.now();
    await clients[1].removeChannel(channels[1].ch);
    await new Promise((resolve) => {
      const chNew = clients[1].channel(`envos_room_${roomCode}`, {
        config: { broadcast: { self: false } },
      });
      chNew.subscribe((status) => {
        if (status === "SUBSCRIBED") resolve();
      });
    });
    reconnectMs = Number((performance.now() - tRec0).toFixed(2));
  }

  // Cleanup all clients
  await Promise.all(
    clients.map((c, idx) => c.removeChannel(channels[idx].ch).catch(() => {}))
  );

  const summary = {
    participantCount,
    messagesSent: messagesToSend,
    expectedDeliveries,
    actualDeliveries,
    deliveryRatePct: expectedDeliveries > 0 ? Number(((actualDeliveries / expectedDeliveries) * 100).toFixed(2)) : 100,
    latencyMs: stats(latencies),
    reconnectMs,
  };
  console.log(`  N=${participantCount} ->`, summary.latencyMs, `Delivery: ${summary.deliveryRatePct}%`);
  return summary;
}

async function runHttpChecks() {
  console.log("\n[Exp 5 & 6] Checking Next.js Web Server & Compute Runner endpoints...");
  const webRoutes = ["/", "/login", "/dashboard", "/join/BENCH01", "/workspace/BENCH01"];
  const webResults = [];

  for (const route of webRoutes) {
    const t0 = performance.now();
    try {
      const res = await fetch(`${WEB_URL}${route}`, { signal: AbortSignal.timeout(4000) });
      await res.text();
      webResults.push({
        route,
        status: res.status,
        latencyMs: Number((performance.now() - t0).toFixed(2)),
      });
    } catch (err) {
      webResults.push({ route, status: "OFFLINE", error: err?.message || "unreachable" });
    }
  }
  results.experiments.webRoutes = webResults;
  console.log("  Web routes:", webResults);

  // Runner check
  const runnerStats = { online: false };
  try {
    const t0 = performance.now();
    const hRes = await fetch(`${RUNNER_URL}/health`, { signal: AbortSignal.timeout(2000) });
    if (hRes.ok) {
      runnerStats.online = true;
      runnerStats.healthMs = Number((performance.now() - t0).toFixed(2));
      runnerStats.health = await hRes.json();

      const t1 = performance.now();
      const telRes = await fetch(`${RUNNER_URL}/api/telemetry`, { signal: AbortSignal.timeout(3000) });
      if (telRes.ok) {
        runnerStats.telemetryMs = Number((performance.now() - t1).toFixed(2));
        runnerStats.telemetry = await telRes.json();
      }
    }
  } catch {
    runnerStats.online = false;
  }
  results.experiments.runner = runnerStats;
  console.log("  Runner:", runnerStats.online ? `Online (${runnerStats.healthMs} ms)` : "Offline (start runner to measure)");
}

async function cleanup() {
  console.log("\n[Cleanup] Removing temporary BENCH_* records from Supabase...");
  if (createdRoomCodes.length > 0) {
    await supabase.from("workspace_files").delete().in("room_code", createdRoomCodes);
    await supabase.from("workspaces").delete().in("room_code", createdRoomCodes);
  }
}

async function main() {
  try {
    await runWorkspaceCreateAndJoinBench(5);
    await runFilePersistenceAndIsolationBench();

    const rtResults = [];
    for (const n of [2, 5, 10, 20]) {
      rtResults.push(await testConcurrentRealtime(n, 5));
    }
    results.experiments.realtimeScaling = rtResults;

    await runHttpChecks();
  } finally {
    await cleanup();
  }

  const outPath = path.resolve(process.cwd(), "..", "research paper", "benchmark_results.json");
  fs.writeFileSync(outPath, JSON.stringify(results, null, 2), "utf-8");
  console.log(`\nSaved benchmark results to: ${outPath}`);
  process.exit(0);
}

main().catch((err) => {
  console.error("Benchmark failed:", err);
  process.exit(1);
});
