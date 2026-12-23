import os
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 2100
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY_DARK = (55, 55, 55)
GRAY_LIGHT = (242, 242, 242)
GRAY_MID = (220, 220, 220)


def load_font(bold=False, size=28):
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


def draw_centered_text(draw, cx, y, text, font, fill=BLACK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, fill=fill, font=font)


def draw_arrow_v(draw, x, y1, y2, label="", bidir=True):
    draw.line([x, y1, x, y2], fill=BLACK, width=4)
    ah = 16
    # Down arrow at y2
    draw.polygon([(x, y2), (x - 9, y2 - ah), (x + 9, y2 - ah)], fill=BLACK)
    if bidir:
        draw.polygon([(x, y1), (x - 9, y1 + ah), (x + 9, y1 + ah)], fill=BLACK)
    if label:
        f_lbl = load_font(bold=True, size=24)
        my = (y1 + y2) / 2 - 14
        bbox = draw.textbbox((0, 0), label, font=f_lbl)
        lw, lh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle([x - lw / 2 - 10, my - 4, x + lw / 2 + 10, my + lh + 8], fill=WHITE, outline=BLACK, width=2)
        draw.text((x - lw / 2, my), label, fill=BLACK, font=f_lbl)


# ---- Vector Pictograms (Pure Black & White) ----
def icon_browser_window(draw, cx, cy):
    # Monitor / browser window pictogram
    x1, y1, x2, y2 = cx - 55, cy - 38, cx + 55, cy + 32
    draw.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=WHITE, outline=BLACK, width=3)
    draw.line([x1, y1 + 18, x2, y1 + 18], fill=BLACK, width=3)
    # 3 tiny dots
    for dx in (-38, -26, -14):
        draw.ellipse([cx + dx - 3, y1 + 6, cx + dx + 3, y1 + 12], fill=BLACK)
    # Inner split panes
    draw.line([cx - 18, y1 + 18, cx - 18, y2], fill=BLACK, width=2)
    # Stand
    draw.line([cx - 16, y2 + 12, cx + 16, y2 + 12], fill=BLACK, width=4)
    draw.line([cx, y2, cx, y2 + 12], fill=BLACK, width=4)


def icon_code_ide(draw, cx, cy):
    f_ic = load_font(bold=True, size=34)
    draw.rounded_rectangle([cx - 52, cy - 36, cx + 52, cy + 36], radius=8, fill=WHITE, outline=BLACK, width=3)
    draw_centered_text(draw, cx, cy - 20, "</>", f_ic, BLACK)


def icon_wasm_chip(draw, cx, cy):
    # Microchip pictogram
    draw.rectangle([cx - 34, cy - 34, cx + 34, cy + 34], fill=WHITE, outline=BLACK, width=3)
    draw.rectangle([cx - 18, cy - 18, cx + 18, cy + 18], fill=GRAY_MID, outline=BLACK, width=2)
    for d in (-20, 0, 20):
        draw.line([cx + d, cy - 46, cx + d, cy - 34], fill=BLACK, width=3)
        draw.line([cx + d, cy + 34, cx + d, cy + 46], fill=BLACK, width=3)
        draw.line([cx - 46, cy + d, cx - 34, cy + d], fill=BLACK, width=3)
        draw.line([cx + 34, cy + d, cx + 46, cy + d], fill=BLACK, width=3)


def icon_lock_shield(draw, cx, cy):
    # Padlock pictogram
    draw.arc([cx - 22, cy - 42, cx + 22, cy + 2], start=180, end=360, fill=BLACK, width=4)
    draw.line([cx - 22, cy - 20, cx - 22, cy - 6], fill=BLACK, width=4)
    draw.line([cx + 22, cy - 20, cx + 22, cy - 6], fill=BLACK, width=4)
    draw.rounded_rectangle([cx - 32, cy - 6, cx + 32, cy + 36], radius=6, fill=GRAY_MID, outline=BLACK, width=3)
    draw.ellipse([cx - 6, cy + 8, cx + 6, cy + 20], fill=BLACK)


def icon_broadcast_wave(draw, cx, cy):
    # Wireless broadcast node pictogram
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=BLACK)
    for r in (22, 38):
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=310, end=50, fill=BLACK, width=3)
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=130, end=230, fill=BLACK, width=3)


def icon_database(draw, cx, cy):
    # Cylinder DB pictogram
    x1, x2 = cx - 40, cx + 40
    draw.rectangle([x1, cy - 26, x2, cy + 26], fill=WHITE, outline=BLACK, width=3)
    draw.ellipse([x1, cy - 38, x2, cy - 14], fill=GRAY_MID, outline=BLACK, width=3)
    draw.arc([x1, cy - 12, x2, cy + 12], start=0, end=180, fill=BLACK, width=3)
    draw.arc([x1, cy + 14, x2, cy + 38], start=0, end=180, fill=BLACK, width=3)
    draw.line([x1, cy - 26, x1, cy + 26], fill=BLACK, width=3)
    draw.line([x2, cy - 26, x2, cy + 26], fill=BLACK, width=3)


def icon_laptop_phone(draw, cx, cy):
    # Laptop on left
    draw.rectangle([cx - 62, cy - 30, cx + 4, cy + 16], fill=WHITE, outline=BLACK, width=3)
    draw.polygon([(cx - 72, cy + 16), (cx + 14, cy + 16), (cx + 22, cy + 30), (cx - 80, cy + 30)], fill=GRAY_MID, outline=BLACK)
    # Smartphone on right
    draw.rounded_rectangle([cx + 28, cy - 28, cx + 68, cy + 32], radius=6, fill=WHITE, outline=BLACK, width=3)
    draw.line([cx + 42, cy + 24, cx + 54, cy + 24], fill=BLACK, width=2)


def icon_terminal_stream(draw, cx, cy):
    f_ic = load_font(bold=True, size=34)
    draw.rounded_rectangle([cx - 52, cy - 36, cx + 52, cy + 36], radius=8, fill=BLACK, outline=BLACK, width=3)
    draw_centered_text(draw, cx, cy - 20, ">_", f_ic, WHITE)


def draw_pict_card(draw, box, icon_fn, title, subtitle):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle([x1, y1, x2, y2], radius=14, fill=WHITE, outline=BLACK, width=3)
    cx = (x1 + x2) / 2
    icon_fn(draw, cx, y1 + 78)
    f_t = load_font(bold=True, size=27)
    f_s = load_font(bold=False, size=23)
    draw_centered_text(draw, cx, y1 + 145, title, f_t, BLACK)
    draw_centered_text(draw, cx, y1 + 185, subtitle, f_s, GRAY_DARK)


def main():
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    f_tier = load_font(bold=True, size=32)
    f_sub = load_font(bold=False, size=25)

    # ---------------- TIER 1 (TOP) ----------------
    draw.rounded_rectangle([70, 50, W - 70, 560], radius=20, fill=GRAY_LIGHT, outline=BLACK, width=4)
    draw.rectangle([70, 50, W - 70, 118], fill=GRAY_MID, outline=BLACK, width=4)
    draw_centered_text(draw, W / 2, 66, "TIER 1: CLIENT BROWSER OS & LIGHTWEIGHT EXECUTION", f_tier, BLACK)
    draw_centered_text(draw, W / 2, 134, "Host & Collaborator Web Browsers (Zero Local Installation)", f_sub, GRAY_DARK)

    draw_pict_card(draw, (115, 190, 535, 430), icon_browser_window, "Desktop Window UI", "Dock, Launcher & Windows")
    draw_pict_card(draw, (590, 190, 1010, 430), icon_code_ide, "Code Studio & Apps", "IDE, Browser, Notes, Chat")
    draw_pict_card(draw, (1065, 190, 1485, 430), icon_wasm_chip, "In-Browser Sandbox", "Pyodide Wasm & Blob URLs")

    draw_centered_text(draw, W / 2, 475, "Local Cache (localStorage)  |  Same-Device Tab Sync (BroadcastChannel)", load_font(bold=True, size=24), BLACK)

    # Arrows Tier 1 <-> Tier 2
    draw_arrow_v(draw, 450, 560, 740, "HTTPS / OAuth", bidir=True)
    draw_arrow_v(draw, 1150, 560, 740, "WSS Realtime Sync", bidir=True)

    # ---------------- TIER 2 (MIDDLE) ----------------
    draw.rounded_rectangle([70, 740, W - 70, 1250], radius=20, fill=GRAY_LIGHT, outline=BLACK, width=4)
    draw.rectangle([70, 740, W - 70, 808], fill=GRAY_MID, outline=BLACK, width=4)
    draw_centered_text(draw, W / 2, 756, "TIER 2: CLOUD CONTROL PLANE (SUPABASE & AUTH)", f_tier, BLACK)
    draw_centered_text(draw, W / 2, 824, "Room Governance, Role Permissions & Cross-Device State Sync", f_sub, GRAY_DARK)

    draw_pict_card(draw, (115, 880, 535, 1120), icon_lock_shield, "Auth & Lobby RBAC", "Host / Editor / Viewer Roles")
    draw_pict_card(draw, (590, 880, 1010, 1120), icon_broadcast_wave, "Realtime Broadcast", "Room-Keyed Live Updates")
    draw_pict_card(draw, (1065, 880, 1485, 1120), icon_database, "PostgreSQL Storage", "Room-Isolated Tables & RLS")

    draw_centered_text(draw, W / 2, 1165, "8-Character Room Isolation (ws_XXXXXX)  |  Debounced Cloud Persistence", load_font(bold=True, size=24), BLACK)

    # Arrows Tier 1/2 <-> Tier 3
    draw_arrow_v(draw, 450, 1250, 1450, "WebSocket PTY & FS", bidir=True)
    draw_arrow_v(draw, 1150, 1250, 1450, "CDP Viewport Stream", bidir=True)

    # ---------------- TIER 3 (BOTTOM) ----------------
    draw.rounded_rectangle([70, 1450, W - 70, 1980], radius=20, fill=GRAY_LIGHT, outline=BLACK, width=4)
    draw.rectangle([70, 1450, W - 70, 1518], fill=GRAY_MID, outline=BLACK, width=4)
    draw_centered_text(draw, W / 2, 1466, "TIER 3: DEDICATED COMPUTE RUNNER & BROWSER STREAM", f_tier, BLACK)
    draw_centered_text(draw, W / 2, 1534, "Decoupled Computational Power & Isolated Browser Rendering", f_sub, GRAY_DARK)

    draw_pict_card(draw, (140, 1595, 750, 1845), icon_laptop_phone, "Compute Runner Node", "Secondary Laptop (x64) / Android (ARM64)")
    draw_pict_card(draw, (850, 1595, 1460, 1845), icon_terminal_stream, "Execution & CDP Daemon", "Bash PTY, Disk Watcher & Chromium Stream")

    draw_centered_text(draw, W / 2, 1895, "Hardware Telemetry (CPU / RAM / Storage)  |  1280x800 Canvas Streaming", load_font(bold=True, size=24), BLACK)

    os.makedirs(r"r:\EnvOS\research paper", exist_ok=True)
    os.makedirs(r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams", exist_ok=True)

    out1 = r"r:\EnvOS\research paper\fig1.png"
    out2 = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_ieee_architecture.png"
    img.save(out1, dpi=(300, 300))
    img.save(out2, dpi=(300, 300))
    print("Saved B&W vertical pictographic fig1:", out1)


if __name__ == "__main__":
    main()
