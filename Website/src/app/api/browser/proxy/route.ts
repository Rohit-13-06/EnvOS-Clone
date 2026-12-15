import { NextRequest, NextResponse } from "next/server";

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const target = searchParams.get("url");

  if (!target) {
    return NextResponse.json({ error: "Missing url parameter" }, { status: 400 });
  }

  let targetUrlString = target.trim();
  if (!targetUrlString.startsWith("http://") && !targetUrlString.startsWith("https://")) {
    targetUrlString = "https://" + targetUrlString;
  }

  try {
    const response = await fetch(targetUrlString, {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        Accept:
          "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
      },
      redirect: "follow",
    });

    const contentType = response.headers.get("content-type") || "text/html";

    // If it's HTML, inject <base href="..."> with the final resolved URL origin and link interceptor
    if (contentType.includes("text/html")) {
      let html = await response.text();

      // Resolve final origin after any HTTP 301/302 redirects
      const finalUrl = new URL(response.url || targetUrlString);
      const origin = `${finalUrl.protocol}//${finalUrl.host}`;
      const baseTag = `<base href="${origin}/" target="_self">`;

      const interceptorScript = `
        <script id="lightweight-browser-interceptor">
          (function() {
            // Neutralize framebusting
            try {
              window.top = window.self;
              window.parent = window.self;
            } catch(e) {}

            // Intercept link clicks so navigation stays inside Lightweight Browser proxy
            document.addEventListener('click', function(e) {
              var a = e.target.closest('a');
              if (a && a.href && !a.href.startsWith('javascript:') && !a.href.startsWith('#') && !a.href.startsWith('mailto:')) {
                e.preventDefault();
                window.location.href = '/api/browser/proxy?url=' + encodeURIComponent(a.href);
              }
            }, true);

            // Intercept form submissions
            document.addEventListener('submit', function(e) {
              var form = e.target;
              if (form && form.action) {
                e.preventDefault();
                try {
                  var formData = new FormData(form);
                  var query = new URLSearchParams(formData).toString();
                  var actionUrl = form.action.split('?')[0];
                  var fullUrl = actionUrl + (actionUrl.includes('?') ? '&' : '?') + query;
                  window.location.href = '/api/browser/proxy?url=' + encodeURIComponent(fullUrl);
                } catch(err) {
                  form.submit();
                }
              }
            }, true);
          })();
        </script>
      `;

      if (html.includes("<head>")) {
        html = html.replace("<head>", `<head>${baseTag}${interceptorScript}`);
      } else if (html.includes("<head ")) {
        html = html.replace(/<head[^>]*>/, `$&${baseTag}${interceptorScript}`);
      } else if (html.includes("<html")) {
        html = html.replace(/<html[^>]*>/, `$&<head>${baseTag}${interceptorScript}</head>`);
      } else {
        html = baseTag + interceptorScript + html;
      }

      // Return with X-Frame-Options and Content-Security-Policy stripped out
      return new NextResponse(html, {
        status: response.status,
        headers: {
          "Content-Type": contentType,
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
          "Cache-Control": "public, max-age=60",
        },
      });
    }

    // For other assets (images, css, scripts)
    const buffer = await response.arrayBuffer();
    return new NextResponse(buffer, {
      status: response.status,
      headers: {
        "Content-Type": contentType,
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=300",
      },
    });
  } catch (err: any) {
    // Deliver authentic Lightweight Browser network notice screen
    const errorHtml = `
      <!DOCTYPE html>
      <html lang="en">
        <head>
          <meta charset="utf-8" />
          <title>Lightweight Browser - Connection Notice</title>
          <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
              background-color: #121316;
              color: #e4e4e7;
              font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
              display: flex;
              align-items: center;
              justify-content: center;
              min-height: 100vh;
              padding: 24px;
            }
            .card {
              max-width: 520px;
              width: 100%;
              background: #1c1d22;
              border: 1px solid rgba(255, 255, 255, 0.1);
              border-radius: 16px;
              padding: 32px;
              box-shadow: 0 20px 40px rgba(0,0,0,0.4);
              text-align: center;
            }
            .logo {
              width: 52px;
              height: 52px;
              margin: 0 auto 20px;
              border-radius: 14px;
              background: linear-gradient(135deg, #06b6d4, #10b981);
              display: flex;
              align-items: center;
              justify-content: center;
            }
            h1 { font-size: 20px; font-weight: 700; margin-bottom: 8px; color: #fff; }
            p { font-size: 13px; color: #a1a1aa; line-height: 1.6; margin-bottom: 16px; }
            .url-badge {
              display: inline-block;
              background: rgba(255,255,255,0.06);
              border: 1px solid rgba(255,255,255,0.1);
              padding: 6px 12px;
              border-radius: 8px;
              font-family: monospace;
              font-size: 12px;
              color: #38bdf8;
              word-break: break-all;
              margin-bottom: 24px;
            }
            .buttons { display: flex; gap: 12px; justify-content: center; }
            .btn {
              padding: 10px 18px;
              border-radius: 8px;
              font-size: 13px;
              font-weight: 600;
              text-decoration: none;
              cursor: pointer;
              transition: all 0.2s;
              border: none;
            }
            .btn-primary {
              background: #0284c7;
              color: white;
            }
            .btn-primary:hover { background: #0369a1; }
            .btn-secondary {
              background: rgba(255,255,255,0.08);
              color: #e4e4e7;
              border: 1px solid rgba(255,255,255,0.1);
            }
            .btn-secondary:hover { background: rgba(255,255,255,0.12); }
          </style>
        </head>
        <body>
          <div class="card">
            <div class="logo">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
              </svg>
            </div>
            <h1>Unable to load website</h1>
            <p>Lightweight Browser encountered a network or DNS timeout while connecting to the target server.</p>
            <div class="url-badge">${targetUrlString}</div>
            <div class="buttons">
              <button class="btn btn-primary" onclick="window.location.reload()">Retry Connection</button>
              <a class="btn btn-secondary" href="${targetUrlString}" target="_blank" rel="noopener noreferrer">Open in Host Tab ↗</a>
            </div>
          </div>
        </body>
      </html>
    `;

    return new NextResponse(errorHtml, {
      status: 200,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
      },
    });
  }
}
