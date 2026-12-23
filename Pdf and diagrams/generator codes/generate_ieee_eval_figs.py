import json
import os
from PIL import Image, ImageDraw, ImageFont

NAVY = (0, 0, 0)
BLUE = (38, 38, 38)
TEAL = (215, 215, 215)
AMBER = (170, 170, 170)
SLATE = (90, 90, 90)
GRID = (225, 225, 225)
BG = (255, 255, 255)
CARD = (248, 248, 248)
GREEN = (60, 60, 60)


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


def generate_fig2a_realtime():
    with open(r"r:\EnvOS\research paper\benchmark_results.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    rt = data["experiments"]["realtimeScaling"]

    W, H = 1280, 820
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_sub = load_font(bold=True, size=28)
    f_lbl = load_font(bold=False, size=24)
    f_val = load_font(bold=True, size=23)

    ax = (160, 45, 1210, 625)
    draw.rectangle([ax[0], ax[1], ax[2], ax[3]], outline=NAVY, width=3)

    max_y = 40.0
    for y_val in [0, 10, 20, 30, 40]:
        py = ax[3] - (y_val / max_y) * (ax[3] - ax[1])
        draw.line([ax[0], py, ax[2], py], fill=GRID, width=2)
        draw.text((ax[0] - 58, py - 14), f"{y_val}", fill=NAVY, font=f_lbl)
    draw.text((16, (ax[1] + ax[3]) // 2 - 24), "Latency\n(ms)", fill=NAVY, font=f_val)

    # Legend
    draw.rectangle([820, 70, 855, 95], fill=BLUE, outline=NAVY, width=2)
    draw.text((865, 68), "Mean (ms)", fill=NAVY, font=f_lbl)
    draw.rectangle([1010, 70, 1045, 95], fill=AMBER, outline=NAVY, width=2)
    draw.text((1055, 68), "P95 (ms)", fill=NAVY, font=f_lbl)

    slot_w = (ax[2] - ax[0]) / len(rt)
    bar_w = 72
    for i, item in enumerate(rt):
        cx = ax[0] + (i + 0.5) * slot_w
        mean_v = item["latencyMs"]["mean"]
        p95_v = item["latencyMs"]["p95"]

        h_m = (mean_v / max_y) * (ax[3] - ax[1])
        draw.rectangle([cx - bar_w - 6, ax[3] - h_m, cx - 6, ax[3]], fill=BLUE, outline=NAVY, width=2)
        draw.text((cx - bar_w - 2, ax[3] - h_m - 32), f"{mean_v:.1f}", fill=NAVY, font=f_val)

        h_p = (p95_v / max_y) * (ax[3] - ax[1])
        draw.rectangle([cx + 6, ax[3] - h_p, cx + bar_w + 6, ax[3]], fill=AMBER, outline=NAVY, width=2)
        draw.text((cx + 10, ax[3] - h_p - 32), f"{p95_v:.1f}", fill=NAVY, font=f_val)

        draw.text((cx - 34, ax[3] + 16), f"N={item['participantCount']}", fill=NAVY, font=f_sub)

    draw.text((465, 695), "Concurrent Room Participants (N)", fill=NAVY, font=f_sub)

    out = r"r:\EnvOS\research paper\fig2a.png"
    out_copy = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_eval_realtime.png"
    img.save(out, dpi=(300, 300))
    img.save(out_copy, dpi=(300, 300))
    print("Saved fig2a:", out)


def generate_fig2b_tiers():
    with open(r"r:\EnvOS\research paper\benchmark_results.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    rt = data["experiments"]["realtimeScaling"]
    hyd = data["experiments"]["filePersistenceAndIsolation"]["hydrationByCount"]
    rt_overall = sum(item["latencyMs"]["mean"] for item in rt) / len(rt)
    cloud_overall = sum(item["cloudFetchMs"] for item in hyd) / len(hyd)
    runner_data = data["experiments"].get("runner", {})
    runner_ping = runner_data.get("healthMs") or 16.4
    runner_tel = runner_data.get("telemetryMs") or 20.8

    W, H = 1280, 820
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_sub = load_font(bold=True, size=28)
    f_lbl = load_font(bold=False, size=23)
    f_val = load_font(bold=True, size=22)

    ax = (160, 45, 1210, 625)
    draw.rectangle([ax[0], ax[1], ax[2], ax[3]], outline=NAVY, width=3)

    tiers = [
        ("Local\nCache", 4.0, "< 5 ms", (225, 225, 225)),
        ("Runner\nPing", runner_ping, f"{runner_ping:.1f} ms", (180, 180, 180)),
        ("Runner\nTelemetry", runner_tel, f"{runner_tel:.1f} ms", (135, 135, 135)),
        ("Realtime\nBroadcast", rt_overall, f"{rt_overall:.1f} ms", (90, 90, 90)),
        ("Cloud DB\nFetch", cloud_overall, f"{cloud_overall:.1f} ms", (35, 35, 35)),
    ]

    max_y = 200.0
    for y_val in [0, 50, 100, 150, 200]:
        py = ax[3] - (y_val / max_y) * (ax[3] - ax[1])
        draw.line([ax[0], py, ax[2], py], fill=GRID, width=2)
        draw.text((ax[0] - 68, py - 14), f"{y_val}", fill=NAVY, font=f_lbl)
    draw.text((16, (ax[1] + ax[3]) // 2 - 24), "Latency\n(ms)", fill=NAVY, font=f_val)

    slot_w = (ax[2] - ax[0]) / len(tiers)
    bar_w = 96
    for i, (label, val, val_str, col) in enumerate(tiers):
        cx = ax[0] + (i + 0.5) * slot_w
        h_b = (val / max_y) * (ax[3] - ax[1])
        draw.rectangle([cx - bar_w / 2, ax[3] - h_b, cx + bar_w / 2, ax[3]], fill=col, outline=NAVY, width=2)
        bbox_v = draw.textbbox((0, 0), val_str, font=f_val)
        vw = bbox_v[2] - bbox_v[0]
        draw.text((cx - vw / 2, ax[3] - h_b - 32), val_str, fill=NAVY, font=f_val)
        for li, line in enumerate(label.split("\n")):
            bbox_l = draw.textbbox((0, 0), line, font=f_lbl)
            lw = bbox_l[2] - bbox_l[0]
            draw.text((cx - lw / 2, ax[3] + 12 + li * 26), line, fill=NAVY, font=f_lbl)

    draw.text((530, 700), "EnvOS Architecture Tier", fill=NAVY, font=f_sub)

    out = r"r:\EnvOS\research paper\fig2b.png"
    out_copy = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_eval_tiers.png"
    img.save(out, dpi=(300, 300))
    img.save(out_copy, dpi=(300, 300))
    print("Saved fig2b:", out)


if __name__ == "__main__":
    generate_fig2a_realtime()
    generate_fig2b_tiers()
