import os
from PIL import Image, ImageDraw, ImageFont

W, H = 2400, 1500
BG = (255, 255, 255)
NAVY = (15, 23, 42)
BLUE = (2, 132, 199)
BLUE_LIGHT = (240, 249, 255)
SLATE_BG = (248, 250, 252)
BORDER = (148, 163, 184)
TEXT = (30, 41, 59)
GREEN = (21, 128, 61)
GREEN_BG = (240, 253, 244)
AMBER = (180, 83, 9)
AMBER_BG = (255, 251, 235)


def load_font(bold=False, size=32):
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


def draw_box(draw, xy, title, lines, header_color=NAVY, fill_color=SLATE_BG, border_color=NAVY):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=fill_color, outline=border_color, width=4)
    # Header bar
    draw.rounded_rectangle([x1, y1, x2, y1 + 64], radius=18, fill=header_color)
    draw.rectangle([x1, y1 + 40, x2, y1 + 64], fill=header_color)

    f_head = load_font(bold=True, size=31)
    f_body = load_font(bold=False, size=26)

    # Center header text
    bbox = draw.textbbox((0, 0), title, font=f_head)
    tw = bbox[2] - bbox[0]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 15), title, fill=(255, 255, 255), font=f_head)

    cy = y1 + 82
    for line in lines:
        draw.text((x1 + 24, cy), line, fill=TEXT, font=f_body)
        cy += 38


def draw_arrow(draw, p1, p2, label="", color=BLUE, label_offset=(0, -34)):
    x1, y1 = p1
    x2, y2 = p2
    draw.line([x1, y1, x2, y2], fill=color, width=5)

    # Arrowhead at p2
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    ah = 20
    p_left = (x2 - ah * math.cos(angle - math.pi / 6), y2 - ah * math.sin(angle - math.pi / 6))
    p_right = (x2 - ah * math.cos(angle + math.pi / 6), y2 - ah * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), p_left, p_right], fill=color)

    # Arrowhead at p1 (bidirectional)
    angle_rev = angle + math.pi
    p1_left = (x1 - ah * math.cos(angle_rev - math.pi / 6), y1 - ah * math.sin(angle_rev - math.pi / 6))
    p1_right = (x1 - ah * math.cos(angle_rev + math.pi / 6), y1 - ah * math.sin(angle_rev + math.pi / 6))
    draw.polygon([(x1, y1), p1_left, p1_right], fill=color)

    if label:
        f_lbl = load_font(bold=True, size=24)
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        bbox = draw.textbbox((0, 0), label, font=f_lbl)
        lw, lh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle([mx - lw / 2 - 10, my - 6, mx + lw / 2 + 10, my + lh + 10], fill=(255, 255, 255), outline=color, width=2)
        draw.text((mx - lw / 2, my), label, fill=color, font=f_lbl)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = load_font(bold=True, size=40)
    f_sub = load_font(bold=False, size=27)

    title = "EnvOS: Three-Tier Hybrid Cloud-Edge Virtual Workspace Architecture"
    bbox = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((W - (bbox[2] - bbox[0])) / 2, 28), title, fill=NAVY, font=f_title)

    # Tier 1 Container (Client Presentation & Edge Execution Tier)
    draw.rounded_rectangle([60, 100, W - 60, 620], radius=24, fill=BLUE_LIGHT, outline=BLUE, width=4)
    draw.text((90, 118), "TIER 1: CLIENT PRESENTATION & EDGE EXECUTION LAYER (Zero-Install Web Browser)", fill=BLUE, font=load_font(bold=True, size=30))

    draw_box(
        draw,
        (95, 175, 790, 585),
        "Virtual Desktop OS Shell",
        [
            "• Next.js 16 / React 19 Window Manager",
            "• MacWindow (Drag/Resize/Z-Index)",
            "• MacDock, Launchpad & Spotlight",
            "• Clean Desktop Boot (Zero Popups)",
            "• Lobby & 3-Tier RBAC UI (Host/Ed/View)",
            "• Notes, Team Messages & Finder",
        ],
        header_color=NAVY,
        fill_color=(255, 255, 255),
        border_color=NAVY,
    )

    draw_box(
        draw,
        (830, 175, 1570, 585),
        "Code Studio IDE & Edge Runtime",
        [
            "• Multi-Tab Editor & Triple-Mode Rename",
            "• Pyodide Wasm (Python 3.11 Edge Engine)",
            "• Zero-RTT Client-Side Stdout/Stderr",
            "• GitHub Public Repo Cloner (/api/git/clone)",
            "• Synchronous localStorage Cache (<5 ms)",
            "• BroadcastChannel Same-Browser Sync",
        ],
        header_color=BLUE,
        fill_color=(255, 255, 255),
        border_color=BLUE,
    )

    draw_box(
        draw,
        (1610, 175, 2305, 585),
        "Hybrid Virtual Web Browser",
        [
            "• Multi-Tab LightweightBrowser UI",
            "• Dynamic In-Memory Blob Live Preview",
            "• Isolated Sandboxed Iframe Execution",
            "• HTML5 Canvas Screencast Viewport",
            "• Mouse/Keyboard CDP Input Forwarding",
            "• System Browser OAuth Breakout Bridge",
        ],
        header_color=NAVY,
        fill_color=(255, 255, 255),
        border_color=NAVY,
    )

    # Tier 2 (Left Bottom): Cloud Control Plane
    draw.rounded_rectangle([60, 770, 1170, 1430], radius=24, fill=GREEN_BG, outline=GREEN, width=4)
    draw.text((90, 788), "TIER 2: CLOUD CONTROL PLANE (Supabase & Auth)", fill=GREEN, font=load_font(bold=True, size=30))

    draw_box(
        draw,
        (95, 845, 610, 1395),
        "Auth & Identity Gate",
        [
            "• Supabase Auth (Email/OAuth)",
            "• Disposable-Email Blocker",
            "• Resend Email Verification",
            "• Room Code Router (ws_XXXXXX)",
            "• Lobby Admission State",
        ],
        header_color=GREEN,
        fill_color=(255, 255, 255),
        border_color=GREEN,
    )

    draw_box(
        draw,
        (640, 845, 1135, 1395),
        "Cloud Sync & Storage",
        [
            "• PostgreSQL (workspaces)",
            "• Room-Isolated workspace_files",
            "• Supabase Realtime Broadcast",
            "• Cross-Device File/Chat/Notes",
            "• Debounced Cloud Persistence",
        ],
        header_color=GREEN,
        fill_color=(255, 255, 255),
        border_color=GREEN,
    )

    # Tier 3 (Right Bottom): Compute Runner & CDP Daemon
    draw.rounded_rectangle([1230, 770, W - 60, 1430], radius=24, fill=AMBER_BG, outline=AMBER, width=4)
    draw.text((1260, 788), "TIER 3: DECOUPLED RUNNER & CDP DAEMON", fill=AMBER, font=load_font(bold=True, size=30))

    draw_box(
        draw,
        (1265, 845, 1805, 1395),
        "EnvOS Compute Runner",
        [
            "• Express + ws (/stream, :5000)",
            "• node-pty Real Bash Sessions",
            "• chokidar Disk File Watcher",
            "• systeminformation Telemetry",
            "• Room-Scoped SSD Storage",
        ],
        header_color=AMBER,
        fill_color=(255, 255, 255),
        border_color=AMBER,
    )

    draw_box(
        draw,
        (1835, 845, 2305, 1395),
        "Chromium CDP Daemon",
        [
            "• Headless Chrome/Edge Bridge",
            "• WebSocket Stream (:9224)",
            "• 1280x800 JPEG Screencast",
            "• Anti-Detection Stealth Inject",
            "• Persistent Cookie Profile",
        ],
        header_color=NAVY,
        fill_color=(255, 255, 255),
        border_color=NAVY,
    )

    # Inter-Tier Arrows
    draw_arrow(draw, (520, 620), (520, 770), "HTTPS / OAuth / RLS", color=GREEN, label_offset=(0, -22))
    draw_arrow(draw, (960, 620), (960, 770), "WSS Realtime Broadcast", color=GREEN, label_offset=(0, -22))
    draw_arrow(draw, (1480, 620), (1480, 770), "WS /stream & REST :5000", color=AMBER, label_offset=(0, -22))
    draw_arrow(draw, (2060, 620), (2060, 770), "WS CDP Stream :9224", color=NAVY, label_offset=(0, -22))

    os.makedirs(r"r:\EnvOS\research paper", exist_ok=True)
    os.makedirs(r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams", exist_ok=True)

    out1 = r"r:\EnvOS\research paper\fig1.png"
    out2 = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\envos_ieee_architecture.png"
    img.save(out1, dpi=(300, 300))
    img.save(out2, dpi=(300, 300))
    print("Saved architecture diagrams:", out1, out2)


if __name__ == "__main__":
    main()
