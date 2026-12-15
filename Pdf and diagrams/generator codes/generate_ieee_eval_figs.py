import json
import os
from PIL import Image, ImageDraw, ImageFont

NAVY = (15, 23, 42)
BLUE = (2, 132, 199)
TEAL = (13, 148, 136)
AMBER = (217, 119, 6)
SLATE = (100, 116, 139)
GRID = (226, 232, 240)
BG = (255, 255, 255)
CARD = (248, 250, 252)
GREEN = (21, 128, 61)


def load_font(bold=False, size=26):
    candidates = (
        ["C:/Windows/Fonts/timesbd.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/times.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_fig2_benchmarks():
    with open(r"r:\EnvOS\research paper\benchmark_results.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    rt = data["experiments"]["realtimeScaling"]
    hyd = data["experiments"]["filePersistenceAndIsolation"]["hydrationByCount"]

    W, H = 2400, 980
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = load_font(bold=True, size=34)
    f_sub = load_font(bold=True, size=26)
    f_lbl = load_font(bold=False, size=22)
    f_val = load_font(bold=True, size=21)

    # Panel (a): Concurrent Realtime Broadcast Latency (Mean & P95)
    ax1 = (160, 140, 1120, 820)
    draw.rectangle([ax1[0], ax1[1], ax1[2], ax1[3]], outline=NAVY, width=3)
    draw.text((220, 45), "(a) Realtime Broadcast Latency vs. Concurrent Users (100% Delivery)", fill=NAVY, font=f_sub)

    max_y1 = 40.0
    for y_val in [0, 10, 20, 30, 40]:
        py = ax1[3] - (y_val / max_y1) * (ax1[3] - ax1[1])
        draw.line([ax1[0], py, ax1[2], py], fill=GRID, width=2)
        draw.text((ax1[0] - 58, py - 14), f"{y_val}", fill=NAVY, font=f_lbl)
    draw.text((16, (ax1[1] + ax1[3]) // 2 - 20), "Latency\n(ms)", fill=NAVY, font=f_val)

    # Legend for Panel (a)
    draw.rectangle([740, 165, 775, 190], fill=BLUE)
    draw.text((785, 163), "Mean (ms)", fill=NAVY, font=f_lbl)
    draw.rectangle([920, 165, 955, 190], fill=AMBER)
    draw.text((965, 163), "P95 (ms)", fill=NAVY, font=f_lbl)

    slot_w = (ax1[2] - ax1[0]) / len(rt)
    bar_w = 68
    for i, item in enumerate(rt):
        cx = ax1[0] + (i + 0.5) * slot_w
        mean_v = item["latencyMs"]["mean"]
        p95_v = item["latencyMs"]["p95"]

        # Mean bar
        h_m = (mean_v / max_y1) * (ax1[3] - ax1[1])
        draw.rectangle([cx - bar_w - 6, ax1[3] - h_m, cx - 6, ax1[3]], fill=BLUE, outline=NAVY, width=2)
        draw.text((cx - bar_w - 2, ax1[3] - h_m - 30), f"{mean_v:.1f}", fill=BLUE, font=f_val)

        # P95 bar
        h_p = (p95_v / max_y1) * (ax1[3] - ax1[1])
        draw.rectangle([cx + 6, ax1[3] - h_p, cx + bar_w + 6, ax1[3]], fill=AMBER, outline=NAVY, width=2)
        draw.text((cx + 10, ax1[3] - h_p - 30), f"{p95_v:.1f}", fill=AMBER, font=f_val)

        # X label
        draw.text((cx - 32, ax1[3] + 18), f"N={item['participantCount']}", fill=NAVY, font=f_sub)

    draw.text((470, 895), "Concurrent Room Participants (N)", fill=NAVY, font=f_sub)

    # Panel (b): Cloud File Hydration Latency vs File Count
    ax2 = (1350, 140, 2320, 820)
    draw.rectangle([ax2[0], ax2[1], ax2[2], ax2[3]], outline=NAVY, width=3)
    draw.text((1420, 45), "(b) Cloud File Fetch Latency vs. Workspace File Count", fill=NAVY, font=f_sub)

    max_y2 = 250.0
    for y_val in [0, 50, 100, 150, 200, 250]:
        py = ax2[3] - (y_val / max_y2) * (ax2[3] - ax2[1])
        draw.line([ax2[0], py, ax2[2], py], fill=GRID, width=2)
        draw.text((ax2[0] - 68, py - 14), f"{y_val}", fill=NAVY, font=f_lbl)
    draw.text((1225, (ax2[1] + ax2[3]) // 2 - 20), "Latency\n(ms)", fill=NAVY, font=f_val)

    slot_w2 = (ax2[2] - ax2[0]) / len(hyd)
    pts = []
    for i, item in enumerate(hyd):
        cx = ax2[0] + (i + 0.5) * slot_w2
        fv = item["cloudFetchMs"]
        py = ax2[3] - (fv / max_y2) * (ax2[3] - ax2[1])
        pts.append((cx, py, fv, item["fileCount"]))

    for i in range(len(pts) - 1):
        draw.line([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]], fill=TEAL, width=6)

    for cx, py, fv, fc in pts:
        r = 12
        draw.ellipse([cx - r, py - r, cx + r, py + r], fill=TEAL, outline=NAVY, width=3)
        draw.text((cx - 38, py - 42), f"{fv:.1f} ms", fill=TEAL, font=f_val)
        draw.text((cx - 48, ax2[3] + 18), f"{fc} file{'s' if fc > 1 else ''}", fill=NAVY, font=f_sub)

    draw.text((1660, 895), "Workspace File Count", fill=NAVY, font=f_sub)

    out_fig2 = r"r:\EnvOS\research paper\fig2.png"
    out_copy = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_eval_benchmarks.png"
    img.save(out_fig2, dpi=(300, 300))
    img.save(out_copy, dpi=(300, 300))
    print("Saved fig2:", out_fig2)


def generate_fig3_sequence():
    W, H = 2400, 1280
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_head = load_font(bold=True, size=28)
    f_lbl = load_font(bold=True, size=23)
    f_step = load_font(bold=False, size=22)

    actors = [
        ("Host Browser\n(Client 1)", 320, NAVY),
        ("Next.js App &\nAuth Gate", 860, BLUE),
        ("Supabase DB &\nRealtime", 1480, GREEN),
        ("Guest Browser\n(Client 2)", 2060, AMBER),
    ]

    # Actor boxes & lifelines
    for name, cx, col in actors:
        draw.rounded_rectangle([cx - 170, 50, cx + 170, 160], radius=14, fill=CARD, outline=col, width=4)
        lines = name.split("\n")
        for idx, l in enumerate(lines):
            bbox = draw.textbbox((0, 0), l, font=f_head)
            tw = bbox[2] - bbox[0]
            draw.text((cx - tw / 2, 68 + idx * 36), l, fill=col, font=f_head)
        # Dashed lifeline
        for y in range(175, 1210, 26):
            draw.line([cx, y, cx, min(y + 14, 1210)], fill=SLATE, width=3)

    def seq_arrow(x1, x2, y, text, col=NAVY, dashed=False):
        if dashed:
            step = 24 if x2 > x1 else -24
            curr = x1
            while (curr < x2 and step > 0) or (curr > x2 and step < 0):
                nxt = curr + step * 0.6
                if (step > 0 and nxt > x2) or (step < 0 and nxt < x2):
                    nxt = x2
                draw.line([curr, y, nxt, y], fill=col, width=4)
                curr += step
        else:
            draw.line([x1, y, x2, y], fill=col, width=4)

        # Arrowhead
        ah = 18
        if x2 > x1:
            draw.polygon([(x2, y), (x2 - ah, y - 9), (x2 - ah, y + 9)], fill=col)
        else:
            draw.polygon([(x2, y), (x2 + ah, y - 9), (x2 + ah, y + 9)], fill=col)

        mid = (x1 + x2) / 2
        bbox = draw.textbbox((0, 0), text, font=f_step)
        tw = bbox[2] - bbox[0]
        draw.rectangle([mid - tw / 2 - 8, y - 34, mid + tw / 2 + 8, y - 4], fill=BG)
        draw.text((mid - tw / 2, y - 32), text, fill=col, font=f_step)

    steps = [
        (320, 860, 240, "1. Authenticate (OAuth / Resend Verified Email)", NAVY, False),
        (860, 1480, 325, "2. INSERT workspace row (ws_XXXXXX) [RLS Verified]", GREEN, False),
        (1480, 320, 410, "3. Return Room Code & Clean Desktop Shell", GREEN, True),
        (2060, 860, 505, "4. Open /join/ws_XXXXXX Invite Link", AMBER, False),
        (2060, 320, 595, "5. Broadcast MEMBER_JOIN -> Waiting Room Lobby", AMBER, False),
        (320, 2060, 685, "6. Host Admits & Assigns Role (Host / Editor / Viewer)", NAVY, False),
        (320, 320 + 10, 760, "", NAVY, False),
        (320, 1480, 785, "7. Code Edit -> localStorage (<5ms) + Realtime Broadcast", BLUE, False),
        (1480, 2060, 875, "8. Deliver FILES_UPDATE (~24-29 ms) to Guest IDE", BLUE, True),
        (320, 1480, 965, "9. Debounced UPSERT to workspace_files (PostgreSQL)", GREEN, False),
        (2060, 2060, 1060, "", AMBER, False),
    ]

    for x1, x2, y, txt, col, dsh in steps:
        if txt:
            seq_arrow(x1, x2, y, txt, col=col, dashed=dsh)

    # Edge compute callout box on Host
    draw.rounded_rectangle([110, 1020, 620, 1140], radius=12, fill=(240, 249, 255), outline=BLUE, width=3)
    draw.text((135, 1040), "10. Edge Execution (Pyodide Wasm)", fill=BLUE, font=f_lbl)
    draw.text((135, 1078), "Runs Python 3.11 locally (0 server RTT)", fill=NAVY, font=f_step)

    # RBAC callout box on Guest
    draw.rounded_rectangle([1760, 1020, 2320, 1140], radius=12, fill=(255, 251, 235), outline=AMBER, width=3)
    draw.text((1785, 1040), "11. Role-Governed Enforcement", fill=AMBER, font=f_lbl)
    draw.text((1785, 1078), "Viewer edits blocked; Editor edits synced", fill=NAVY, font=f_step)

    out_fig3 = r"r:\EnvOS\research paper\fig3.png"
    out_copy = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_sequence_diagram.png"
    img.save(out_fig3, dpi=(300, 300))
    img.save(out_copy, dpi=(300, 300))
    print("Saved fig3:", out_fig3)


if __name__ == "__main__":
    generate_fig2_benchmarks()
    generate_fig3_sequence()
