import copy
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

PPT_PATH = r"r:\EnvOS\Project Stage-II- Review Template.pptx"

DARK = RGBColor(0x0F, 0x17, 0x2A)
TEXT_CLR = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HDR_BG = RGBColor(0x0F, 0x17, 0x2A)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)


def clone_slide(prs, src_slide):
    new_slide = prs.slides.add_slide(src_slide.slide_layout)
    for sh in list(new_slide.shapes):
        sp = sh._element
        sp.getparent().remove(sp)
    for sh in src_slide.shapes:
        if sh.shape_type == 13:
            continue
        el = copy.deepcopy(sh.element)
        new_slide.shapes._spTree.insert_element_before(el, "p:extLst")
    return new_slide


def move_slide_to(prs, old_index, new_index):
    slides = prs.slides._sldIdLst
    el = slides[old_index]
    slides.remove(el)
    slides.insert(new_index, el)


def set_slide_title(slide, new_title):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.top < Inches(1.0) and sh.text_frame.text.strip():
            tf = sh.text_frame
            for p in tf.paragraphs:
                if p.runs:
                    p.runs[0].text = new_title
                    for r in p.runs[1:]:
                        r.text = ""
                else:
                    p.text = new_title
            break


def get_slide_title(slide):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.top < Inches(1.0) and sh.text_frame.text.strip():
            return sh.text_frame.text.strip()
    return ""


def find_body_shape(slide):
    for sh in slide.shapes:
        if sh.has_text_frame and ("Times New Roman" in sh.text_frame.text or "• " in sh.text_frame.text):
            return sh
    return None


def remove_content_pictures(slide):
    for sh in list(slide.shapes):
        if sh.shape_type == 13 and sh.top > Inches(1.0):
            sp = sh._element
            sp.getparent().remove(sp)


def set_shape_bullets(shape, bullets, font_size=21, left=0.55, top=1.15, width=9.95, height=6.55, space_after=6):
    shape.left = Inches(left)
    shape.top = Inches(top)
    shape.width = Inches(width)
    shape.height = Inches(height)

    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    tf.clear()

    for idx, line in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.space_before = Pt(1)
        run = p.add_run()
        run.text = f"• {line}"
        run.font.name = "Times New Roman"
        run.font.size = Pt(font_size)
        run.font.color.rgb = TEXT_CLR


def format_cell(cell, text, font_size=11, bold=False, color=TEXT_CLR, bg_color=None, align=PP_ALIGN.LEFT):
    cell.text = ""
    if bg_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Times New Roman"
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def main():
    prs = Presentation(PPT_PATH)

    if len(prs.slides) == 15:
        for src_idx in range(13, 1, -1):
            src_slide = prs.slides[src_idx]
            clone = clone_slide(prs, src_slide)
            new_idx = len(prs.slides) - 1
            move_slide_to(prs, new_idx, src_idx + 1)
            base_title = get_slide_title(src_slide)
            set_slide_title(clone, f"{base_title} (Contd.)")

    assert len(prs.slides) == 27, f"Expected 27 slides, got {len(prs.slides)}"

    # SLIDE 1 is left untouched as in the initial uploaded template

    # SLIDE 2: Presentation Outline
    s2 = prs.slides[1]
    for sh in s2.shapes:
        if sh.has_text_frame and "mplementation" in sh.text_frame.text:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if "mplementation" in r.text:
                        r.text = r.text.replace("mplementation", "Implementation")

    sections_content = [
        # Section 1: Problem Statement (Slides 3 & 4 -> indices 2, 3)
        (
            2,
            [
                "Environment Drift Across Team Machines: Developers on Windows, macOS, and Linux maintain mismatched Python, Node.js, and system library versions.",
                "Broken Builds & Onboarding Delays: Code that runs cleanly on one teammate's laptop frequently fails on another's, wasting project hours on setup debugging.",
                "Heavy Local Virtualization Overhead: Desktop hypervisors such as VirtualBox and Docker Desktop reserve 8–16 GB of RAM and high CPU cycles.",
                "Hardware Barriers in Academic Labs: Budget or older student laptops slow down noticeably when running a local VM alongside a browser and code editor.",
                "Manual Dependency Troubleshooting: Beginners spend excessive effort resolving PATH variables, missing compilers, and OS-specific package conflicts.",
            ],
            [
                "Single-User Desktop Architecture: Traditional operating systems do not natively support shared multi-user rooms, live editing, or role permissions.",
                "Fragmented Collaboration Tools: Teams must juggle separate screen-sharing calls, chat apps, and manual file transfers to collaborate remotely.",
                "High Cloud VM Hosting Costs: Commercial cloud IDEs provision dedicated remote containers per session, causing recurring server bills and startup delays.",
                "Interactive Latency for Simple Tasks: Running trivial Python scripts or HTML previews on a remote cloud VM introduces avoidable network round-trip lag.",
                "Need for a Hybrid Solution: Teams require a browser-based workspace with role governance, strict room isolation, and minimal cloud compute overhead.",
            ],
        ),
        # Section 2: Objectives & Scope (Slides 5 & 6 -> indices 4, 5)
        (
            4,
            [
                "Zero-Install Browser OS: Deliver a familiar multi-window desktop interface directly inside any modern web browser without local SDK setup.",
                "Clean Desktop Boot Experience: Launch workspaces onto an uncluttered desktop with Dock, Launcher, and Spotlight search rather than forced pop-ups.",
                "Role-Governed Team Rooms: Allow a Host to generate unique 8-character room codes (ws_XXXXXX) and manage incoming collaborators via a Waiting Room Lobby.",
                "Three-Tier Access Control: Enforce clear Host, Editor, and Viewer roles so team members only perform actions permitted for their responsibility.",
                "Strict Per-Room Session Isolation: Segregate local browser caches and PostgreSQL file storage by room code so projects never leak between sessions.",
            ],
            [
                "Hybrid Edge & Runner Execution: Run lightweight Python 3.11 scripts in-browser via Pyodide WebAssembly while offloading native shells to a Compute Runner.",
                "Instant In-Memory Web Previews: Compile HTML, CSS, and JavaScript projects into sandboxed Blob URLs inside the virtual browser without open ports.",
                "Real-Time Cross-Device Sync: Combine localStorage caching, BroadcastChannel, and Supabase Realtime Broadcast for instant updates across reloads and devices.",
                "Integrated Productivity Suite: Unify Code Studio IDE, Lightweight Web Browser, Finder, Collaborative Notes, Team Messages, and Settings in one tab.",
                "Scope of Stage-II Review I: Complete UI, authentication, lobby RBAC, IDE, virtual browser, cross-device sync, and Windows/Android runner nodes.",
            ],
        ),
        # Section 3: Literature Survey & Gap Analysis (Slides 7 & 8 -> indices 6, 7)
        (
            6,
            [
                "Gazelle (Wang et al., USENIX Security): Models the web browser as a multi-principal OS kernel managing display multiplexing and cross-origin isolation.",
                "Web as an App Platform (Taivalsaari & Mikkonen, SEAA): Establishes browser runtimes as portable alternatives to host-dependent desktop software.",
                "WebAssembly (Haas et al., ACM PLDI) & Pyodide (Droettboom et al., SciPy): Compile CPython into memory-safe browser bytecode for zero-RTT execution.",
                "CRDTs (Shapiro et al., SSS) & OT (Sun & Ellis, CSCW): Provide mathematical foundations for conflict-free real-time state synchronization.",
                "NIST RBAC (Ferraiolo et al., ACM TISSEC) & Firecracker (Agache et al., NSDI): Formalize role hierarchies and lightweight multi-tenant isolation.",
            ],
            [
                "GitHub Codespaces & Gitpod: Provision full cloud Linux containers, but incur continuous per-minute VM costs and Kubernetes pod spin-up delays.",
                "Replit: Offers multiplayer browser editing, yet free-tier containers sleep on inactivity and all routine execution remains tied to remote servers.",
                "Visual Studio Code Server: Decouples the editor from a remote SSH host, focusing on single-developer workflows without Waiting Room lobbies.",
                "Apache Guacamole: Streams full RDP/VNC pixels over WebSockets, creating continuous bandwidth overhead even for minor text edits.",
                "Identified Research Gap: Existing platforms lack a zero-install collaborative workspace combining in-browser Wasm execution, Lobby RBAC, and a decoupled Runner.",
            ],
        ),
    ]

    for base_idx, part1, part2 in sections_content:
        set_shape_bullets(find_body_shape(prs.slides[base_idx]), part1, font_size=21, space_after=6)
        set_shape_bullets(find_body_shape(prs.slides[base_idx + 1]), part2, font_size=21, space_after=6)

    # Section 4: Proposed Methodology / Workflow (Slides 9 & 10 -> indices 8, 9)
    remove_content_pictures(prs.slides[8])
    set_shape_bullets(find_body_shape(prs.slides[8]), [
        "Step 1 — Authentication & Onboarding: Users sign up or log in using email/password (disposable domains blocked, Resend verification) or Google OAuth.",
        "Step 2 — Workspace Creation: Authenticated Hosts create named workspaces, generating an 8-character room code (ws_XXXXXX) and shareable invite URL.",
        "Step 3 — Waiting Room Lobby & Admission: Collaborators open /join/[roomCode], wait in the lobby, and are admitted by the Host as Editor or Viewer.",
        "Step 4 — Clean Desktop Launch: The workspace opens to an uncluttered desktop with Dock, Spotlight, and Launchpad—no forced pop-up windows.",
        "Step 5 — File Creation & Import: Editors create files, use triple-mode inline renaming, or clone public GitHub repositories directly into the IDE.",
    ], font_size=21, space_after=6)

    s_meth2 = prs.slides[9]
    remove_content_pictures(s_meth2)
    set_shape_bullets(find_body_shape(s_meth2), [
        "Step 6 — Dual-Layer Persistence: Edits save synchronously to localStorage (<5 ms) to prevent reload loss and debounce (500 ms) to PostgreSQL.",
        "Step 7 — Live Cross-Device Sync: BroadcastChannel updates local tabs while Supabase Realtime Broadcast syncs remote collaborators.",
        "Step 8 — Hybrid Execution: Short Python scripts run locally in Pyodide Wasm; native bash shells run on the Compute Runner.",
        "Step 9 — Live App Preview: Web apps render via Blob URLs or Chromium CDP.",
    ], font_size=21, left=0.45, top=1.15, width=5.00, height=6.55, space_after=6)
    if os.path.exists(r"r:\EnvOS\research paper\fig3.png"):
        s_meth2.shapes.add_picture(r"r:\EnvOS\research paper\fig3.png", Inches(5.58), Inches(1.80), width=Inches(5.05))

    # Section 5: System Architecture (Slides 11 & 12 -> indices 10, 11)
    remove_content_pictures(prs.slides[10])
    set_shape_bullets(find_body_shape(prs.slides[10]), [
        "Tier 1 — Client Browser OS: Runs inside any standard browser with zero installation. Hosts movable MacWindow containers, MacDock, Launchpad, and Spotlight.",
        "Tier 1 — Integrated Apps & Edge Compute: Includes Code Studio IDE, Finder, Notes, Messages, Lightweight Browser, Pyodide Python 3.11 Wasm, and Blob URL previews.",
        "Tier 2 — Cloud Control Plane (Supabase): Coordinates user authentication, disposable-email filtering, Waiting Room Lobby state, and Host/Editor/Viewer roles.",
        "Tier 2 — Isolated Sync & Storage: Stores workspace metadata and files under normalized room codes with Row-Level Security and Realtime Broadcast.",
        "Tier 3 — Dedicated Compute Runner & Browser Stream: Connects over WebSockets to an external Express + node-pty runner node and Chromium CDP daemon.",
    ], font_size=21, space_after=6)

    s_arch2 = prs.slides[11]
    remove_content_pictures(s_arch2)
    set_shape_bullets(find_body_shape(s_arch2), [
        "Dedicated Computational Power: External node runs real bash pseudo-terminal sessions (node-pty) and multi-file builds outside the browser sandbox.",
        "Physical Disk & Telemetry: Watches room directories on disk (chokidar) and streams live CPU, RAM, and storage stats to Mission Control.",
        "Cross-Platform Portability: Verified on both Windows x64 secondary laptops and Android ARM64 devices running Termux.",
        "Isolated Browser Stream: Headless Chromium streams 1280x800 JPEG frames to an HTML5 canvas over WebSockets.",
    ], font_size=21, left=0.45, top=1.15, width=5.25, height=6.55, space_after=6)
    if os.path.exists(r"r:\EnvOS\research paper\fig1.png"):
        s_arch2.shapes.add_picture(r"r:\EnvOS\research paper\fig1.png", Inches(5.90), Inches(1.15), height=Inches(6.55))

    # Section 6: Module-wise Implementation Progress (Slides 13 & 14 -> indices 12, 13)
    set_shape_bullets(find_body_shape(prs.slides[12]), [
        "Authentication & Verification (100%): Email/password login, disposable-email validator, Resend verification emails, and iframe-safe Google OAuth.",
        "Dashboard & Room Management (100%): Create/launch/delete workspaces, export backups, configure Runner URL, and view live hardware telemetry.",
        "Workspace Joining & Lobby RBAC (100%): Shareable invite links (/join/[roomCode]), Host admission controls, active roster popover, and Host/Editor/Viewer roles.",
        "Virtual Desktop OS Shell (100%): Clean desktop boot, movable/resizable MacWindow with z-index layering, Dock, Launchpad, and Spotlight (Ctrl+K).",
        "Collaborative Notes & Team Chat (100%): Real-time room-scoped messaging and shared workspace notes synchronized across active peers.",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[13]), [
        "Code Studio IDE & Isolation (100%): Multi-tab editor, gutter-synced scrolling, triple-mode file rename (double-click, pencil, F2), and empty-room isolation.",
        "GitHub Repository Import (100%): Clones public GitHub repository trees directly into the workspace explorer via REST API without local Git.",
        "Edge Execution & Virtual Browser (100%): Client-side Pyodide Python 3.11 terminal, Blob URL live previews, and local Chromium CDP screencast.",
        "Cross-Device Realtime Sync (Implemented): Hybrid BroadcastChannel + Supabase Realtime Broadcast for files, chat, lobby events, and notes.",
        "Compute Runner Node (Implemented): Dedicated Windows x64 and Android ARM64 runner nodes streaming telemetry, PTY shells, and workspace FS.",
    ], font_size=21, space_after=6)

    # Section 7: Implementation (Slides 15 & 16 -> indices 14, 15)
    set_shape_bullets(find_body_shape(prs.slides[14]), [
        "Frontend Stack: Next.js 16.3.6 (App Router), React 19.2.8, TypeScript 5, Tailwind CSS v4, and Framer Motion 13.4.",
        "Windowing & IDE Engineering: Pointer-clamped dragging, 8-directional resizing (min 320x240), gutter-synced wheel scrolling, and blur-debounced renaming.",
        "Backend API Routes: Next.js Route Handlers manage auth registration/verification, OAuth callbacks, browser proxy/stream, and GitHub cloning.",
        "Database Schema: Two Supabase PostgreSQL tables (workspaces and workspace_files) with composite conflict keys on (room_code, file_path).",
        "Data Hygiene: Legacy starter signatures are filtered on hydration and deleted IDE files are automatically pruned from PostgreSQL.",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[15]), [
        "Real-Time Sync & Recovery: Supabase Realtime WebSockets with per-tab echo prevention, synchronous localStorage hydration, and 500 ms debounced DB upserts.",
        "Edge Runtimes: Pyodide WebAssembly runs Python 3.11 in-browser; HTML/CSS/JS projects compile to sandboxed in-memory Blob URLs.",
        "Compute Runner Stack: Node.js, Express, ws, node-pty, chokidar, and systeminformation handle native shells, disk watching, and CPU/RAM telemetry.",
        "Browser Isolation & Security: Chromium CDP streams 1280x800 canvas frames with stealth scripts; Supabase RLS blocks unauthenticated DB writes.",
        "UI Role Guards: WorkspaceIde disables file creation, editing, renaming, and deletion whenever a collaborator holds the Viewer role.",
    ], font_size=21, space_after=6)

    # Section 8: Testing Strategy & Test Results (Slides 17 & 18 -> indices 16, 17)
    set_shape_bullets(find_body_shape(prs.slides[16]), [
        "Testbed Configuration: Primary Windows 11 host (Node v22.14, Next.js 16.3.6, Chrome), Supabase cloud (ap-northeast-2), and external Runners.",
        "Concurrent Realtime Scaling (N = 2, 5, 10, 20): Achieved 100% message delivery across all 165 deliveries with 23.9–27.0 ms mean latency.",
        "Disconnection Recovery: Re-subscribing a dropped client at N=5 restored live room updates in 25.83 ms.",
        "Steady-State Cloud DB Fetch (10 Trials): Warmed PostgreSQL reads across 1–20 files averaged 136.26–178.54 ms.",
        "Next.js Route Latency: Warm routes responded in 85.7–193.2 ms (/workspace/BENCH01 in 85.7 ms; /dashboard in 120.6 ms).",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[17]), [
        "Session Isolation & RLS Security: Cross-room queries returned 0 leaked files; 5/5 unauthenticated DB INSERT attempts were rejected by RLS.",
        "Role Enforcement Check: Incognito Viewer testing confirmed file creation, editing, and deletion are blocked while live Host updates sync.",
        "Client Memory Footprint: Active workspace tab consumed 88,132 KB (86.1 MB) RAM in Chrome Task Manager.",
        "Edge Execution Speed: Local Pyodide Python 3.11 scripts executed inside the IDE terminal in milliseconds with zero server RTT.",
        "Runner Nodes: Laptop 2 (i7-5500U, 15.91 GB RAM) pinged in 16.44 ms (10.5–16.4 ms range); Android ARM64 (7.21 GB RAM) streamed telemetry over Wi-Fi.",
    ], font_size=21, space_after=6)

    # Section 9: Results & Discussion (Slides 19 & 20 -> indices 18, 19)
    remove_content_pictures(prs.slides[18])
    set_shape_bullets(find_body_shape(prs.slides[18]), [
        "Flat Multi-User Latency: Keeping mean propagation between 23.9 and 27.0 ms up to 20 users proves Realtime Broadcast handles classroom-scale rooms cleanly.",
        "Massive Memory Savings: 86.1 MB browser tab footprint uses less than 2% of the 8–16 GB RAM required by local VirtualBox or Docker setups.",
        "Justified Hybrid Caching: Local hydration (<5 ms) is ~30x faster than cross-region PostgreSQL reads (154.3 ms), preventing reload lag.",
        "Cross-Platform Compute Offloading: Both Windows x64 and Android ARM64 devices operated reliably as Tier-3 compute runners.",
        "Identified Bottlenecks: Cold Turbopack dev compilation took 1.17–1.91 s (removed in production builds); Viewer RBAC is currently UI-enforced.",
    ], font_size=21, space_after=6)

    s_res2 = prs.slides[19]
    remove_content_pictures(s_res2)
    set_shape_bullets(find_body_shape(s_res2), [
        "Fig. 3 (Top): Realtime Broadcast mean (23.9–27.0 ms) and P95 latency remain stable across N = 2, 5, 10, 20 users with 100% delivery.",
        "Fig. 4 (Bottom): Tier-wise latency shows why Local Cache (<5 ms), Runner (16.4–20.8 ms), and Realtime (25.4 ms) outperform Cloud DB RTT (154.3 ms).",
        "Snapshot Sync Trade-off: Full-map broadcasts work for small teams, while line-level CRDTs will prevent same-line edit overwrites.",
    ], font_size=21, left=0.45, top=1.15, width=4.95, height=6.55, space_after=6)
    if os.path.exists(r"r:\EnvOS\research paper\fig2a.png"):
        s_res2.shapes.add_picture(r"r:\EnvOS\research paper\fig2a.png", Inches(5.55), Inches(1.15), width=Inches(5.00))
    if os.path.exists(r"r:\EnvOS\research paper\fig2b.png"):
        s_res2.shapes.add_picture(r"r:\EnvOS\research paper\fig2b.png", Inches(5.55), Inches(4.45), width=Inches(5.00))

    # Section 10: Work Plan Until Final Review (Slides 21 & 22 -> indices 20, 21)
    set_shape_bullets(find_body_shape(prs.slides[20]), [
        "Phase 1 — Line-Level CRDT Editing: Integrate Yjs CRDT merging so multiple Editors can modify the same file line simultaneously without overwrite conflicts.",
        "Phase 2 — Database-Level Role Enforcement: Move Editor vs. Viewer restrictions from client UI checks into cryptographic PostgreSQL RLS policies.",
        "Phase 3 — Runner Token Security: Add signed JWT authentication on all Compute Runner REST and WebSocket endpoints.",
        "Phase 4 — Production Build Profiling: Benchmark compiled Next.js production bundles to eliminate dev-mode cold-compile route latency.",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[21]), [
        "Phase 5 — Bidirectional Git Workflows: Add authenticated Git commit, branch switching, and push support inside Code Studio.",
        "Phase 6 — Multi-Node Container Scaling: Package envos-runner into isolated Docker sandboxes to balance heavier workloads across concurrent rooms.",
        "Phase 7 — Cloud Browser Hosting: Extend local Chromium CDP streaming for remote access without local daemon setup.",
        "Phase 8 — DICON-2027 & Final Stage-II Evaluation: Submit camera-ready IEEE paper and complete multi-user load testing for final review.",
    ], font_size=21, space_after=6)

    # Section 11: Conclusion (Slides 23 & 24 -> indices 22, 23)
    set_shape_bullets(find_body_shape(prs.slides[22]), [
        "EnvOS delivers a browser-based Cloud Operating System with Collaborative Virtual Workspaces that removes local setup friction.",
        "The three-tier design keeps the desktop UI and lightweight Python execution in-browser while coordinating state in the cloud and running native shells on a Compute Runner.",
        "Room-isolated storage, Waiting Room Lobby admission, and Host/Editor/Viewer roles keep shared sessions organized and secure.",
        "Integrated Code Studio, Virtual Browser, Finder, Notes, and Team Messages eliminate switching between disconnected tools.",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[23]), [
        "Live testing confirms 100% Realtime delivery under 27 ms up to 20 users, 86.1 MB browser RAM usage, and zero cross-room file leakage.",
        "Cross-platform runner validation on both Windows x64 and Android ARM64 hardware shows that everyday spare devices can power shared workspaces.",
        "Combining local-first hydration (<5 ms) with decoupled compute avoids costly always-on cloud VMs while preserving responsiveness.",
        "EnvOS provides a practical, low-cost, and accessible virtual computing platform for academic labs, coding workshops, and distributed teams.",
    ], font_size=21, space_after=6)

    # Section 12: References (Slides 25 & 26 -> indices 24, 25)
    set_shape_bullets(find_body_shape(prs.slides[24]), [
        "[1] H. J. Wang et al., 'The Multi-Principal OS Construction of the Gazelle Web Browser,' Proc. 18th USENIX Security Symposium, 2009, pp. 417–432.",
        "[2] M. Shapiro et al., 'Conflict-Free Replicated Data Types,' Proc. 13th Int. Symp. Stabilization, Safety, and Security (SSS), 2011, pp. 386–400.",
        "[3] A. Haas et al., 'Bringing the Web up to Speed with WebAssembly,' Proc. 38th ACM SIGPLAN Conf. (PLDI), 2017, pp. 185–200.",
        "[4] A. Agache et al., 'Firecracker: Lightweight Virtualization for Serverless Applications,' Proc. 17th USENIX NSDI, 2020, pp. 419–434.",
        "[5] C. Sun and C. Ellis, 'Operational Transformation in Real-Time Groupware Systems,' Proc. ACM CSCW, 1998, pp. 59–68.",
    ], font_size=21, space_after=6)
    set_shape_bullets(find_body_shape(prs.slides[25]), [
        "[6] D. F. Ferraiolo et al., 'Proposed NIST Standard for Role-Based Access Control,' ACM Trans. Info. and System Security (TISSEC), vol. 4, no. 3, 2001.",
        "[7] A. Taivalsaari and T. Mikkonen, 'The Web as an Application Platform: The Next 20 Years,' Proc. 44th Euromicro Conf. (SEAA), 2018, pp. 183–190.",
        "[8] M. Droettboom et al., 'Pyodide: Bringing the Scientific Python Ecosystem to the Browser,' Proc. SciPy Conf., 2021.",
        "[9] N. J. Willey and S. E. Henderson, 'Remote Browser Isolation: Concepts, Architecture, and Security Benefits,' IEEE Security & Privacy, 2020.",
        "[10] I. Fette and A. Melnikov, 'The WebSocket Protocol,' IETF RFC 6455, Dec. 2011.",
    ], font_size=21, space_after=6)

    prs.save(PPT_PATH)
    print(f"Successfully generated full 27-slide PPT (21pt):", PPT_PATH)


if __name__ == "__main__":
    main()
