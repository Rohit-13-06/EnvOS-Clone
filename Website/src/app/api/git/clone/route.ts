import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const rawRepo = body.repoUrl?.trim() || "";
    let requestedBranch = body.branch?.trim() || "";

    if (!rawRepo) {
      return NextResponse.json(
        { error: "GitHub repository URL or 'owner/repo' is required" },
        { status: 400 }
      );
    }

    // Parse owner and repo name
    // Matches:
    // https://github.com/owner/repo
    // github.com/owner/repo
    // owner/repo
    let clean = rawRepo
      .replace(/^https?:\/\//, "")
      .replace(/^github\.com\//, "")
      .replace(/\.git$/, "")
      .replace(/\/$/, "");

    const parts = clean.split("/");
    if (parts.length < 2) {
      return NextResponse.json(
        {
          error:
            "Invalid repository format. Please use 'owner/repo' or 'https://github.com/owner/repo'",
        },
        { status: 400 }
      );
    }

    const owner = parts[0];
    const repo = parts[1];

    const headers: Record<string, string> = {
      "User-Agent": "EnvOS-Web-IDE/1.0",
      Accept: "application/vnd.github.v3+json",
    };

    // 1. Fetch repository metadata to find default branch
    let defaultBranch = requestedBranch || "main";
    try {
      const repoRes = await fetch(`https://api.github.com/repos/${owner}/${repo}`, {
        headers,
        signal: AbortSignal.timeout(4000),
      });

      if (repoRes.ok) {
        const repoData = await repoRes.json();
        defaultBranch = requestedBranch || repoData.default_branch || "main";
      } else if (repoRes.status === 404) {
        return NextResponse.json(
          { error: `Repository '${owner}/${repo}' was not found or is private.` },
          { status: 404 }
        );
      }
    } catch {
      // If repo info fails, proceed with default branch
    }

    const branch = requestedBranch || defaultBranch;

    // 2. Fetch git tree recursively
    let treeItems: Array<{ path: string; type: string; size?: number }> = [];
    try {
      const treeRes = await fetch(
        `https://api.github.com/repos/${owner}/${repo}/git/trees/${branch}?recursive=1`,
        {
          headers,
          signal: AbortSignal.timeout(5000),
        }
      );

      if (treeRes.ok) {
        const treeData = await treeRes.json();
        if (Array.isArray(treeData.tree)) {
          treeItems = treeData.tree;
        }
      }
    } catch {
      // Fallback below
    }

    // Filter text files, ignoring binaries and node_modules
    const IGNORED_PREFIXES = ["node_modules/", ".git/", ".next/", "dist/", "build/"];
    const BINARY_EXTENSIONS = [
      ".png",
      ".jpg",
      ".jpeg",
      ".gif",
      ".ico",
      ".webp",
      ".svg",
      ".pdf",
      ".zip",
      ".tar",
      ".gz",
      ".wasm",
      ".exe",
      ".dll",
      ".mp4",
      ".mp3",
      ".woff",
      ".woff2",
      ".ttf",
      ".eot",
      ".lock",
    ];

    const eligibleBlobs = treeItems
      .filter((item) => item.type === "blob")
      .filter((item) => !IGNORED_PREFIXES.some((prefix) => item.path.startsWith(prefix)))
      .filter((item) => !BINARY_EXTENSIONS.some((ext) => item.path.toLowerCase().endsWith(ext)))
      // Cap at 40 files to prevent browser memory exhaustion
      .slice(0, 40);

    const files: Record<string, string> = {};

    if (eligibleBlobs.length > 0) {
      // Fetch contents in parallel (batches of 8)
      const fetchBatch = async (items: typeof eligibleBlobs) => {
        await Promise.all(
          items.map(async (item) => {
            try {
              const rawUrl = `https://raw.githubusercontent.com/${owner}/${repo}/${branch}/${item.path}`;
              const contentRes = await fetch(rawUrl, {
                signal: AbortSignal.timeout(4000),
              });
              if (contentRes.ok) {
                const text = await contentRes.text();
                // Store with normalized path
                files[item.path] = text;
              }
            } catch {
              // Ignore single file fetch error
            }
          })
        );
      };

      for (let i = 0; i < eligibleBlobs.length; i += 8) {
        await fetchBatch(eligibleBlobs.slice(i, i + 8));
      }
    } else {
      // Fallback: fetch common root files directly from raw.githubusercontent
      const COMMON_FILES = [
        "README.md",
        "package.json",
        "index.html",
        "index.js",
        "main.py",
        "app.js",
        "style.css",
        "styles.css",
        "script.js",
      ];

      await Promise.all(
        COMMON_FILES.map(async (fileName) => {
          try {
            const rawUrl = `https://raw.githubusercontent.com/${owner}/${repo}/${branch}/${fileName}`;
            const res = await fetch(rawUrl, { signal: AbortSignal.timeout(3000) });
            if (res.ok) {
              const text = await res.text();
              files[fileName] = text;
            }
          } catch {}
        })
      );
    }

    const fileCount = Object.keys(files).length;
    if (fileCount === 0) {
      return NextResponse.json(
        {
          error: `Could not retrieve text files from '${owner}/${repo}' on branch '${branch}'. Please verify the repository name and branch.`,
        },
        { status: 400 }
      );
    }

    return NextResponse.json({
      success: true,
      repo: `${owner}/${repo}`,
      branch,
      files,
      count: fileCount,
    });
  } catch (err: any) {
    return NextResponse.json(
      { error: err?.message || "Failed to clone repository" },
      { status: 500 }
    );
  }
}

