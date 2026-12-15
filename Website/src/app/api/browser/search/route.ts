import { NextRequest, NextResponse } from "next/server";

export interface SearchResultItem {
  id: string;
  title: string;
  url: string;
  domain: string;
  snippet: string;
  source?: string;
  tag?: string;
}

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const q = searchParams.get("q")?.trim();

  if (!q) {
    return NextResponse.json({ results: [], instantAnswer: null });
  }

  // 1. Math calculation check
  let mathResult: string | null = null;
  try {
    if (/^[\d\s+\-*/^().%]+$/.test(q) && /[+\-*/]/.test(q)) {
      const sanitized = q.replace(/\^/g, "**");
      // eslint-disable-next-line no-new-func
      const answer = Function(`'use strict'; return (${sanitized})`)();
      if (typeof answer === "number" && !isNaN(answer)) {
        mathResult = `${q} = ${answer}`;
      }
    }
  } catch {
    // Ignore math errors
  }

  const results: SearchResultItem[] = [];
  let instantAnswer: any = null;

  // 2. Curated quick matches for developer essentials
  const lowerQ = q.toLowerCase();
  if (lowerQ.includes("hitam")) {
    results.push({
      id: "hitam-erp-direct",
      title: "HITAM ERP Portal - Webpros India (College Automation Package)",
      url: "https://www.webprosindia.com/hitam/",
      domain: "www.webprosindia.com",
      snippet:
        "Official College Automation Package for Hyderabad Institute of Technology and Management (HITAM). Check student attendance, internal marks, fee payments, and notices.",
      source: "College Portal",
      tag: "Official ERP",
    });
    results.push({
      id: "hitam-moodle-direct",
      title: "HITAM Moodle Learning Management System",
      url: "https://moodle.hitam.org/",
      domain: "moodle.hitam.org",
      snippet:
        "Access course materials, engineering assignments, online submissions, and lecture notes on HITAM Moodle.",
      source: "LMS",
      tag: "Moodle",
    });
  }

  if (lowerQ === "chatgpt" || lowerQ.startsWith("chatgpt ") || lowerQ.endsWith(" chatgpt")) {
    results.push({
      id: "chatgpt-direct",
      title: "ChatGPT - OpenAI Official Chatbot",
      url: "https://chatgpt.com/",
      domain: "chatgpt.com",
      snippet:
        "A conversational AI by OpenAI designed to provide answers, assist with programming, draft content, and reason across complex topics.",
      source: "OpenAI",
      tag: "Official AI",
    });
  }

  if (lowerQ.includes("rohit") || lowerQ.includes("portfolio")) {
    results.push({
      id: "rohit-portfolio-direct",
      title: "Rohit Yerrarapu - Developer Portfolio & Projects",
      url: "https://rohityerrarapu.me",
      domain: "rohityerrarapu.me",
      snippet:
        "Personal website and developer portfolio of Rohit Yerrarapu featuring full-stack applications, EnvOS, and software projects.",
      source: "Portfolio",
      tag: "Creator",
    });
  }

  if (lowerQ.includes("lightweight") || lowerQ.includes("xyloblonk")) {
    results.push({
      id: "lightweight-browser-direct",
      title: "xyloblonk/lightweight-browser - GitHub",
      url: "https://github.com/xyloblonk/lightweight-browser",
      domain: "github.com",
      snippet:
        "An open-source minimalist browser based on Electron with a RAM footprint of less than 300MB, built-in Ghostery and SponsorBlock.",
      source: "GitHub",
      tag: "Open Source",
    });
  }

  // 3. Live Web Search via DuckDuckGo HTML scraping
  try {
    const searchRes = await fetch(
      `https://html.duckduckgo.com/html/?q=${encodeURIComponent(q)}`,
      {
        headers: {
          "User-Agent":
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
          Accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
          "Accept-Language": "en-US,en;q=0.9",
        },
        signal: AbortSignal.timeout(3500),
      }
    );

    if (searchRes.ok) {
      const html = await searchRes.text();
      const blocks = html.split('<div class="result results_links');

      for (let i = 1; i < blocks.length; i++) {
        const block = blocks[i];

        const titleMatch = block.match(
          /<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/i
        );
        if (!titleMatch) continue;

        const rawHref = titleMatch[1];
        const title = titleMatch[2].replace(/<[^>]+>/g, "").trim();

        let targetUrl = rawHref;
        const uddgMatch = rawHref.match(/[?&]uddg=([^&]+)/);
        if (uddgMatch) {
          try {
            targetUrl = decodeURIComponent(uddgMatch[1]);
          } catch {
            // Keep rawHref if decode fails
          }
        }

        // Avoid adding duplicate URLs if already in curated results
        if (results.some((r) => r.url === targetUrl)) continue;

        const snippetMatch = block.match(
          /<a[^>]+class="result__snippet"[^>]*>([\s\S]*?)<\/a>/i
        );
        const snippet = snippetMatch
          ? snippetMatch[1].replace(/<[^>]+>/g, "").trim()
          : "";

        let domain = "";
        try {
          domain = new URL(targetUrl).hostname;
        } catch {
          domain = targetUrl;
        }

        results.push({
          id: `web-res-${results.length}`,
          title,
          url: targetUrl,
          domain,
          snippet,
          source: domain,
          tag: "Web",
        });

        if (results.length >= 10) break;
      }
    }
  } catch {
    // Continue to Wikipedia / fallback if live search times out
  }

  // 4. Live Wikipedia Summary for definitions and knowledge
  try {
    const wikiUrl = `https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(
      q.replace(/\s+/g, "_")
    )}`;
    const wikiRes = await fetch(wikiUrl, {
      headers: { "User-Agent": "EnvOS-LightweightBrowser/1.0" },
      signal: AbortSignal.timeout(2000),
    });

    if (wikiRes.ok) {
      const wikiData = await wikiRes.json();
      if (wikiData.title && wikiData.extract) {
        instantAnswer = {
          title: wikiData.title,
          subtitle: wikiData.description || "Wikipedia Encyclopedia",
          snippet: wikiData.extract,
          url:
            wikiData.content_urls?.desktop?.page ||
            `https://en.wikipedia.org/wiki/${encodeURIComponent(wikiData.title)}`,
          imageUrl: wikiData.thumbnail?.source,
        };

        if (!results.some((r) => r.url.includes("wikipedia.org"))) {
          results.unshift({
            id: "wiki-main",
            title: `${wikiData.title} - Wikipedia`,
            url:
              wikiData.content_urls?.desktop?.page ||
              `https://en.wikipedia.org/wiki/${encodeURIComponent(wikiData.title)}`,
            domain: "en.wikipedia.org",
            snippet: wikiData.extract,
            source: "Wikipedia",
            tag: "Encyclopedia",
          });
        }
      }
    }
  } catch {
    // Continue
  }

  // 5. Ultimate Fallback (guarantees results are never empty)
  if (results.length === 0) {
    results.push(
      {
        id: "gen-1",
        title: `${q} — Documentation, Guides & Overview`,
        url: `https://en.wikipedia.org/wiki/${encodeURIComponent(
          q.replace(/\s+/g, "_")
        )}`,
        domain: "en.wikipedia.org",
        snippet: `Explore references, technical specifications, and community documentation for ${q}.`,
        source: "Wikipedia",
        tag: "Documentation",
      },
      {
        id: "gen-2",
        title: `${q} on GitHub — Repositories & Open Source`,
        url: `https://github.com/search?q=${encodeURIComponent(q)}`,
        domain: "github.com",
        snippet: `Discover code libraries, packages, CLI tools, and open source repositories related to ${q}.`,
        source: "GitHub",
        tag: "Open Source",
      },
      {
        id: "gen-3",
        title: `Search "${q}" on Google`,
        url: `https://www.google.com/search?q=${encodeURIComponent(q)}`,
        domain: "google.com",
        snippet: `Browse comprehensive Google web search results, news, articles, and discussions about ${q}.`,
        source: "Google Search",
        tag: "Web",
      }
    );
  }

  return NextResponse.json({
    query: q,
    mathResult,
    instantAnswer,
    results,
  });
}
