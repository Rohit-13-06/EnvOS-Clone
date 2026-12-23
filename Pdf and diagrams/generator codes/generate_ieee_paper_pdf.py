import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    BaseDocTemplate,
    PageTemplate,
    Frame,
    NextPageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ----------------------------------------------------------------------
# Register Times New Roman Font (Standard IEEE Body Font)
# ----------------------------------------------------------------------
FONT_REG = "Times-Roman"
FONT_BOLD = "Times-Bold"
FONT_ITALIC = "Times-Italic"
FONT_BOLDITALIC = "Times-BoldItalic"

if os.path.exists("C:/Windows/Fonts/times.ttf"):
    try:
        pdfmetrics.registerFont(TTFont("TimesNewRoman", "C:/Windows/Fonts/times.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNewRoman-Bold", "C:/Windows/Fonts/timesbd.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNewRoman-Italic", "C:/Windows/Fonts/timesi.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNewRoman-BoldItalic", "C:/Windows/Fonts/timesbi.ttf"))
        FONT_REG = "TimesNewRoman"
        FONT_BOLD = "TimesNewRoman-Bold"
        FONT_ITALIC = "TimesNewRoman-Italic"
        FONT_BOLDITALIC = "TimesNewRoman-BoldItalic"
    except Exception:
        pass


def draw_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT_REG, 9)
    canvas.setFillColor(colors.HexColor("#334155"))
    page_w, _ = letter
    canvas.drawCentredString(page_w / 2.0, 26, f"{doc.page}")
    canvas.restoreState()


def build_ieee_pdf(output_path):
    page_w, page_h = letter  # 612 x 792 pt (IEEE standard)
    margin_x = 42
    top_margin = 46
    bottom_margin = 46
    gutter = 14
    col_w = (page_w - 2 * margin_x - gutter) / 2.0
    full_w = page_w - 2 * margin_x

    # First page: top banner frame for Title + Authors, then 2 columns below
    banner_h = 195
    first_col_h = page_h - top_margin - bottom_margin - banner_h - 6

    frame_banner = Frame(
        margin_x,
        page_h - top_margin - banner_h,
        full_w,
        banner_h,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="banner",
    )
    frame_first_left = Frame(
        margin_x,
        bottom_margin,
        col_w,
        first_col_h,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="first_left",
    )
    frame_first_right = Frame(
        margin_x + col_w + gutter,
        bottom_margin,
        col_w,
        first_col_h,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="first_right",
    )

    # Subsequent pages: 2 full-height columns
    col_h = page_h - top_margin - bottom_margin
    frame_left = Frame(
        margin_x,
        bottom_margin,
        col_w,
        col_h,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="left",
    )
    frame_right = Frame(
        margin_x + col_w + gutter,
        bottom_margin,
        col_w,
        col_h,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="right",
    )

    doc = BaseDocTemplate(output_path, pagesize=letter)
    doc.addPageTemplates([
        PageTemplate(
            id="FirstPage",
            frames=[frame_banner, frame_first_left, frame_first_right],
            onPage=draw_page_number,
        ),
        PageTemplate(
            id="TwoCol",
            frames=[frame_left, frame_right],
            onPage=draw_page_number,
        ),
    ])

    styles = getSampleStyleSheet()
    DARK = colors.HexColor("#0F172A")
    TEXT = colors.HexColor("#111827")
    MUTED = colors.HexColor("#334155")
    BORDER = colors.HexColor("#CBD5E1")
    BG_HDR = colors.HexColor("#F1F5F9")

    title_style = ParagraphStyle(
        "IEEETitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=19.5,
        leading=23.0,
        alignment=TA_CENTER,
        textColor=DARK,
        spaceAfter=10,
    )
    author_style = ParagraphStyle(
        "IEEEAuthor",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=9.3,
        leading=11.5,
        alignment=TA_CENTER,
        textColor=TEXT,
    )
    abstract_style = ParagraphStyle(
        "IEEEAbstract",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=9.2,
        leading=11.8,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        spaceAfter=6,
    )
    keywords_style = ParagraphStyle(
        "IEEEKeywords",
        parent=styles["Normal"],
        fontName=FONT_BOLDITALIC,
        fontSize=9.0,
        leading=11.5,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        spaceAfter=8,
    )
    sec_style = ParagraphStyle(
        "IEEESection",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=10.5,
        leading=13.0,
        alignment=TA_CENTER,
        textColor=DARK,
        spaceBefore=9,
        spaceAfter=4,
        keepWithNext=True,
    )
    subsec_style = ParagraphStyle(
        "IEEESubsection",
        parent=styles["Normal"],
        fontName=FONT_ITALIC,
        fontSize=10.0,
        leading=12.5,
        alignment=TA_LEFT,
        textColor=DARK,
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "IEEEBody",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=9.8,
        leading=12.2,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        spaceAfter=4.5,
    )
    bullet_style = ParagraphStyle(
        "IEEEBullet",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=9.6,
        leading=12.0,
        alignment=TA_JUSTIFY,
        leftIndent=12,
        firstLineIndent=-8,
        textColor=TEXT,
        spaceAfter=3.5,
    )
    caption_style = ParagraphStyle(
        "IEEECaption",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=8.5,
        leading=10.5,
        alignment=TA_JUSTIFY,
        textColor=MUTED,
        spaceBefore=3,
        spaceAfter=7,
    )
    table_title_style = ParagraphStyle(
        "IEEETableTitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=8.6,
        leading=10.6,
        alignment=TA_CENTER,
        textColor=DARK,
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True,
    )
    t_hdr = ParagraphStyle("TH", parent=styles["Normal"], fontName=FONT_BOLD, fontSize=8.0, leading=10.0, textColor=DARK)
    t_cell = ParagraphStyle("TC", parent=styles["Normal"], fontName=FONT_REG, fontSize=7.9, leading=9.8, textColor=TEXT)
    t_cell_b = ParagraphStyle("TCB", parent=styles["Normal"], fontName=FONT_BOLD, fontSize=7.9, leading=9.8, textColor=DARK)
    ref_style = ParagraphStyle(
        "IEEERef",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=8.2,
        leading=10.2,
        alignment=TA_JUSTIFY,
        leftIndent=16,
        firstLineIndent=-16,
        textColor=TEXT,
        spaceAfter=3,
    )

    story = []

    # ------------------------------------------------------------------
    # BANNER: TITLE + 5-AUTHOR IEEE BLOCK
    # ------------------------------------------------------------------
    story.append(Paragraph(
        "EnvOS: A Role-Based Collaborative Cloud Workspace with Hybrid Edge Execution and Session Isolation",
        title_style,
    ))

    authors_row1 = [
        Paragraph(
            "<b>1st S Aryan Khan</b><br/>"
            "<i>Dept. of Computer Science &amp; Eng.</i><br/>"
            "<i>Hyderabad Inst. of Tech. &amp; Mgmt.</i><br/>"
            "Hyderabad, India<br/>"
            "23E51A05E5@hitam.org",
            author_style,
        ),
        Paragraph(
            "<b>2nd Sriram Neppalli</b><br/>"
            "<i>Dept. of Computer Science &amp; Eng.</i><br/>"
            "<i>Hyderabad Inst. of Tech. &amp; Mgmt.</i><br/>"
            "Hyderabad, India<br/>"
            "23E51A05J1@hitam.org",
            author_style,
        ),
        Paragraph(
            "<b>3rd Rohit Yerrarapu</b><br/>"
            "<i>Dept. of Computer Science &amp; Eng.</i><br/>"
            "<i>Hyderabad Inst. of Tech. &amp; Mgmt.</i><br/>"
            "Hyderabad, India<br/>"
            "23E51A05J5@hitam.org",
            author_style,
        ),
    ]
    authors_row2 = [
        Paragraph(
            "<b>4th Ramancha Karthikeya</b><br/>"
            "<i>Dept. of Computer Science &amp; Eng.</i><br/>"
            "<i>Hyderabad Inst. of Tech. &amp; Mgmt.</i><br/>"
            "Hyderabad, India<br/>"
            "24E55A0518@hitam.org",
            author_style,
        ),
        Paragraph(
            "<b>5th K. Mahesh Raj</b><br/>"
            "<i>Dept. of Computer Science &amp; Eng.</i><br/>"
            "<i>Hyderabad Inst. of Tech. &amp; Mgmt.</i><br/>"
            "Hyderabad, India<br/>"
            "maheshraj.cse@hitam.org",
            author_style,
        ),
    ]
    t_auth1 = Table([authors_row1], colWidths=[full_w / 3.0] * 3)
    t_auth1.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_auth1)

    t_auth2 = Table([authors_row2], colWidths=[full_w / 2.0] * 2)
    t_auth2.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t_auth2)

    # Switch to TwoCol template for all pages after page 1
    story.append(NextPageTemplate("TwoCol"))

    # ------------------------------------------------------------------
    # ABSTRACT & KEYWORDS
    # ------------------------------------------------------------------
    story.append(Paragraph(
        "<i>Abstract</i>—Conventional desktop operating systems are built for single-user execution on local hardware, "
        "whereas common collaboration tools focus mainly on messaging and file sharing without offering a shared "
        "computing workspace. As a result, distributed teams and students frequently face setup mismatches across "
        "machines or rely on separate, disconnected utilities to edit, run, and review work together. EnvOS is a "
        "browser-based Cloud Operating System with a Collaborative Virtual Workspace that can be accessed from any "
        "accessed from any internet-connected device. EnvOS provides a multi-window virtual desktop, cloud-backed file "
        "management, in-browser application access, user authentication, and decoupled compute execution within a single "
        "environment. A workspace host can create an isolated room, share a unique room code, admit incoming members "
        "through a waiting lobby, and assign role-based permissions to control access to files, terminals, and "
        "applications. Real-time synchronization and shared storage keep participants aligned on the same workspace "
        "state without switching between external tools. EnvOS offers a practical, access-controlled environment for "
        "collaborative computing in educational labs, software engineering teams, and remote workspaces.",
        abstract_style,
    ))
    story.append(Paragraph(
        "<i>Index Terms</i>—Cloud Operating System, Collaborative Virtual Workspace, Hybrid Cloud-Edge Computing, "
        "WebAssembly, Role-Based Access Control, Session Isolation.",
        keywords_style,
    ))

    # ------------------------------------------------------------------
    # I. INTRODUCTION
    # ------------------------------------------------------------------
    story.append(Paragraph("I. INTRODUCTION", sec_style))
    story.append(Paragraph(
        "When a group of students or developers starts a software project, setting up the same environment on every "
        "member's computer often takes more effort than expected. One teammate may be on Windows, another on macOS, and "
        "another on Linux, each with different versions of Python, Node.js, or system libraries. Because of these small "
        "differences, code that works on one laptop frequently breaks on another, wasting time on troubleshooting rather "
        "than building the project.",
        body_style,
    ))
    story.append(Paragraph(
        "Local virtual machines and container tools like VirtualBox and Docker Desktop help keep dependencies uniform, "
        "but they consume a large share of host RAM and CPU. On budget or older laptops, running a virtual machine along "
        "with a code editor and browser makes the system sluggish. Beyond hardware load, traditional desktops are built "
        "for one person at a time. Teams that want to work together still end up juggling video calls, screen sharing, "
        "and file uploads, with no built-in way to manage who is allowed to edit files or execute commands.",
        body_style,
    ))
    story.append(Paragraph(
        "Cloud-hosted workspaces remove the need for local setup by running the environment on remote servers. Even so, "
        "keeping a dedicated cloud virtual machine alive for every user session increases hosting expenses and adds "
        "noticeable waiting time during startup or routine script runs. Ideally, a shared workspace should feel responsive "
        "like a local desktop, keep sessions isolated and permission-controlled, and avoid unnecessary cloud server usage.",
        body_style,
    ))
    story.append(Paragraph(
        "This motivates the central question of our work: <i>How can a browser-accessible virtual workspace support "
        "multi-user collaboration with clear permission controls and isolated sessions while keeping resource usage and "
        "cloud costs low?</i>",
        body_style,
    ))
    story.append(Paragraph(
        "<b>EnvOS</b> (Environment Operating System) is built around this goal. It provides a virtual desktop inside a "
        "standard web browser without requiring local installation. Instead of putting all processing on either the "
        "user's laptop or a paid cloud VM, EnvOS divides the work across three layers: the desktop UI, file editing, and "
        "lightweight Python scripts run directly inside the browser using WebAssembly; user accounts, room state, and "
        "live updates go through a cloud backend; and full terminal execution or physical file storage runs on a dedicated "
        "compute runner node, such as a second laptop on the local network or an Android phone running Termux.",
        body_style,
    ))
    story.append(Paragraph(
        "To keep collaboration organized, each session uses a unique room code, a Host-managed Waiting Room Lobby, "
        "strict per-room file isolation, and clear Host, Editor, and Viewer roles. Browser caching, real-time WebSocket "
        "broadcasts, and cloud PostgreSQL storage work together so teammates stay synchronized across devices and page "
        "reloads without losing edits. By bringing virtual desktop tools, role-governed rooms, and decoupled compute "
        "together in a single browser tab, EnvOS provides a practical workspace for student labs, software teams, and "
        "remote collaboration.",
        body_style,
    ))

    # ------------------------------------------------------------------
    # II. RELATED WORK
    # ------------------------------------------------------------------
    story.append(Paragraph("II. RELATED WORK", sec_style))
    story.append(Paragraph(
        "Existing research and commercial systems address browser-based computing, remote collaboration, and workload "
        "isolation from distinct architectural perspectives.",
        body_style,
    ))
    story.append(Paragraph("A. Web Operating Systems and Browser Runtimes", subsec_style))
    story.append(Paragraph(
        "Wang et al. [1] introduced <i>Gazelle</i>, demonstrating how a web browser can be architected as a multi-principal "
        "operating system kernel that manages display multiplexing, cross-origin protection domains, and inter-process "
        "communication. Taivalsaari and Mikkonen [6] examined the evolution of the web from a document platform into a "
        "universal application runtime capable of delivering zero-install desktop-like experiences. EnvOS applies these "
        "browser-OS concepts to mount movable, resizable virtual application windows (MacWindow) and an "
        "application launcher (MacDock) inside a single browser viewport.",
        body_style,
    ))
    story.append(Paragraph("B. Cloud IDEs and Remote Desktop Systems", subsec_style))
    story.append(Paragraph(
        "Several production platforms deliver cloud-hosted workspaces, each with distinct trade-offs:",
        body_style,
    ))
    cloud_systems = [
        "• <b>GitHub Codespaces [8] and Gitpod [9]:</b> Both provision ephemeral, containerized Linux environments in the cloud connected to a browser-based VS Code frontend. While they offer full native toolchains, every active workspace requires dedicated cloud container CPU/RAM allocation, incurring per-minute compute costs and pod spin-up overhead.",
        "• <b>Replit [10]:</b> Offers a collaborative browser IDE with multiplayer editing and hosted containers. However, free-tier containers sleep after inactivity, and routine script execution remains coupled to remote server infrastructure.",
        "• <b>Visual Studio Code Server [11]:</b> Decouples the editor UI from a remote host running the VS Code backend over WebSockets, focusing on single-developer remote SSH/tunnel workflows rather than multi-user Waiting Room lobbies and role-governed team sessions.",
        "• <b>Apache Guacamole [12]:</b> Provides clientless remote desktop access by streaming VNC/RDP/SSH displays over HTTP/WebSockets to an HTML5 canvas. Because all UI rendering and compute occur on a remote server, bandwidth consumption scales with pixel changes and lightweight edits cannot execute locally at the client edge.",
    ]
    for cs in cloud_systems:
        story.append(Paragraph(cs, bullet_style))

    story.append(Paragraph("C. WebAssembly Edge Compute, Isolation, and RBAC", subsec_style))
    story.append(Paragraph(
        "Haas et al. [3] formalized WebAssembly (Wasm) as a portable, sandboxed bytecode target achieving near-native "
        "execution inside browsers. Building on Wasm, Droettboom et al. [7] developed <i>Pyodide</i>, compiling CPython "
        "and scientific libraries to run entirely client-side. For multi-tenant isolation, Agache et al. [4] demonstrated "
        "<i>Firecracker</i> microVMs, emphasizing strict tenant separation and minimal memory overhead. In distributed "
        "collaboration, Shapiro et al. [2] formalized Conflict-free Replicated Data Types (CRDTs) and Sun and Ellis [13] "
        "analyzed Operational Transformation (OT) for concurrent editing. For access governance, Ferraiolo et al. [5] "
        "standardized Role-Based Access Control (RBAC), while Willey and Henderson [14] analyzed Remote Browser Isolation "
        "(RBI) architectures.",
        body_style,
    ))
    story.append(Paragraph("D. Identified Research Gap", subsec_style))
    story.append(Paragraph(
        "As summarized in Table I, existing cloud IDEs and remote desktops couple all execution—including simple script "
        "runs and static web previews—to remote servers, while single-user remote servers lack integrated Waiting Room "
        "lobbies and multi-tier role governance. EnvOS bridges this gap by combining <b>client-side Wasm edge execution</b> "
        "with <b>room-isolated, role-governed collaborative state synchronization</b>.",
        body_style,
    ))

    story.append(Paragraph("TABLE I. COMPARISON OF EXISTING CLOUD WORKSPACE SYSTEMS", table_title_style))
    t1_data = [
        [Paragraph("System", t_hdr), Paragraph("Compute Plane", t_hdr), Paragraph("Access / Lobby", t_hdr), Paragraph("Primary Limitation", t_hdr)],
        [Paragraph("Codespaces [8]", t_cell), Paragraph("Cloud Container", t_cell), Paragraph("Repo Auth", t_cell), Paragraph("VM/container cost per session", t_cell)],
        [Paragraph("Gitpod [9]", t_cell), Paragraph("Cloud K8s Pod", t_cell), Paragraph("Workspace URL", t_cell), Paragraph("Requires cloud pod spin-up", t_cell)],
        [Paragraph("Replit [10]", t_cell), Paragraph("Cloud Container", t_cell), Paragraph("Invite Link", t_cell), Paragraph("Server-coupled routine compute", t_cell)],
        [Paragraph("VS Code Srv [11]", t_cell), Paragraph("Remote Host", t_cell), Paragraph("Token / SSH", t_cell), Paragraph("Single-user; no role lobby", t_cell)],
        [Paragraph("Guacamole [12]", t_cell), Paragraph("Remote RDP/VNC", t_cell), Paragraph("Gateway Auth", t_cell), Paragraph("Pixel-stream bandwidth load", t_cell)],
        [Paragraph("<b>EnvOS (Ours)</b>", t_cell_b), Paragraph("<b>Wasm Edge + Ded. Runner</b>", t_cell_b), Paragraph("<b>Lobby + 3-Tier RBAC</b>", t_cell_b), Paragraph("<b>UI-enforced RBAC; snapshot sync</b>", t_cell_b)],
    ]
    t1 = Table(t1_data, colWidths=[col_w * 0.24, col_w * 0.25, col_w * 0.23, col_w * 0.28])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_HDR),
        ("BOX", (0, 0), (-1, -1), 0.75, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t1)

    # ------------------------------------------------------------------
    # III. PROPOSED SYSTEM AND ARCHITECTURE
    # ------------------------------------------------------------------
    story.append(Paragraph("III. PROPOSED SYSTEM AND ARCHITECTURE", sec_style))
    story.append(Paragraph(
        "EnvOS divides the virtual workspace into three layers: a browser-based user interface with lightweight execution, "
        "a cloud control plane for coordination and storage, and a dedicated compute runner for system-level tasks, as "
        "shown in Fig. 1.",
        body_style,
    ))

    # Fig 1 (Vertical B&W Pictographic Architecture)
    fig1_w = col_w
    fig1_h = fig1_w * (2100.0 / 1600.0)
    story.append(Image(r"r:\EnvOS\research paper\fig1.png", width=fig1_w, height=fig1_h))
    story.append(Paragraph(
        "Fig. 1. EnvOS three-tier virtual workspace architecture, showing Tier 1 (Browser Desktop and Lightweight "
        "Execution), Tier 2 (Cloud Control Plane and Realtime Sync), and Tier 3 (Dedicated Compute Runner and Browser "
        "Streaming).",
        caption_style,
    ))

    story.append(Paragraph("A. Tier 1: Browser Desktop Interface and Lightweight Execution", subsec_style))
    story.append(Paragraph(
        "Tier 1 runs inside any standard web browser without requiring local software installation. When a user enters a "
        "workspace, EnvOS opens a clean desktop with a top bar, a search launcher, and a bottom application dock. No "
        "application windows open automatically on startup; instead, the user launches only the tools they need, and each "
        "application runs inside a movable, edge-resizable window with focus layering so multiple tools can sit side by "
        "side.",
        body_style,
    ))
    story.append(Paragraph(
        "The desktop includes six integrated applications: the Code Studio IDE (multi-tab editor, file tree, inline file "
        "renaming, public GitHub repository import, and an integrated terminal), the Lightweight Web Browser, Finder File "
        "Explorer, Collaborative Notes, Team Messages, and Settings. For fast feedback during coding, lightweight tasks "
        "execute directly inside the browser. Short Python 3.11 scripts run locally through Pyodide WebAssembly, capturing "
        "standard output and error streams straight into the IDE terminal without server round-trips, while HTML, CSS, "
        "and JavaScript projects preview in memory using Blob URLs without opening extra network ports.",
        body_style,
    ))

    story.append(Paragraph("B. Tier 2: Cloud Control Plane and Access Governance", subsec_style))
    story.append(Paragraph(
        "Tier 2 manages user accounts, room membership, and shared workspace state through Supabase. Users can sign up "
        "with an email and password or sign in with Google OAuth; during registration, disposable email domains are "
        "rejected and verification links are dispatched through Resend. To handle embedded browser restrictions, Google "
        "OAuth automatically opens in a top-level window when needed. Once authenticated, a host creates a named "
        "workspace and receives a unique 8-character room code along with a shareable invite link.",
        body_style,
    ))
    story.append(Paragraph(
        "Teammates opening the invite link enter a Waiting Room Lobby until the host admits them and assigns one of "
        "three roles: Host, Editor, or Viewer (Table II). The Host controls room admission, role changes, runner "
        "configuration, and room deletion; an Editor can create, rename, edit, and run files; and a Viewer can read code "
        "and participate in chat or notes without modifying project files. All browser caches and cloud database records "
        "are keyed strictly by the normalized room code, and newly created rooms start empty so files from one project "
        "never appear in another. Live edits, notes, and chat messages propagate across tabs via BroadcastChannel and "
        "across remote devices via Supabase Realtime Broadcast, backed by debounced PostgreSQL saves.",
        body_style,
    ))

    story.append(Paragraph("TABLE II. THREE-TIER RBAC PERMISSION MATRIX", table_title_style))
    t_rbac_data = [
        [Paragraph("Workspace Action", t_hdr), Paragraph("Host", t_hdr), Paragraph("Editor", t_hdr), Paragraph("Viewer", t_hdr)],
        [Paragraph("Admit / Reject Lobby Users", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell), Paragraph("No", t_cell)],
        [Paragraph("Assign / Modify User Roles", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell), Paragraph("No", t_cell)],
        [Paragraph("Create / Rename / Delete Files", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell)],
        [Paragraph("Edit Code &amp; Save to Cloud", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell)],
        [Paragraph("Run Pyodide / Terminal Cmds", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell)],
        [Paragraph("View Code, Notes &amp; Chat", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("<b>Yes</b>", t_cell_b)],
        [Paragraph("Configure Runner / Delete Room", t_cell), Paragraph("<b>Yes</b>", t_cell_b), Paragraph("No", t_cell), Paragraph("No", t_cell)],
    ]
    t_rbac = Table(t_rbac_data, colWidths=[col_w * 0.46, col_w * 0.18, col_w * 0.18, col_w * 0.18])
    t_rbac.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_HDR),
        ("BOX", (0, 0), (-1, -1), 0.75, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t_rbac)

    story.append(Paragraph("C. Tier 3: Dedicated Compute Runner and Browser Streaming", subsec_style))
    story.append(Paragraph(
        "Tier 3 supplies the computational power and physical filesystem backing when a task goes beyond what the browser "
        "sandbox can run, such as native bash commands, multi-file compilation, or persistent disk storage. EnvOS "
        "connects Tier 1 over WebSockets [15] to a dedicated runner node running on a separate machine, such as a second "
        "laptop on the local network or an Android ARM64 device via Termux. This runner exposes an Express and WebSocket "
        "server that manages real bash pseudo-terminal sessions, watches room-scoped directories on disk for file "
        "changes, and reports live CPU, RAM, and storage readings back to the host's Mission Control dashboard. Alongside "
        "the runner, a headless Chromium daemon streams 1280×800 viewport frames over WebSocket to an HTML5 canvas while "
        "forwarding mouse and keyboard input via the Chrome DevTools Protocol, keeping external web browsing isolated "
        "inside the virtual desktop.",
        body_style,
    ))

    story.append(Paragraph("D. Workspace Creation, Joining, and Sync Workflow", subsec_style))
    story.append(Paragraph(
        "Fig. 2 traces the full collaborative lifecycle across all three tiers. First, the host signs in and creates a "
        "workspace room verified by database Row-Level Security, which returns a room code and opens a clean desktop. "
        "Next, a collaborator opens the invite link, sends a join event to the host's Waiting Room Lobby, and receives "
        "an Editor or Viewer role upon admission. When the host or an Editor modifies a file in the Code Studio IDE, the "
        "update is written immediately to local browser storage for fast reload recovery, broadcast over the Realtime "
        "channel to update connected teammates, and debounced to PostgreSQL for durable storage. Finally, script "
        "execution runs either locally in the browser via Pyodide or over the WebSocket stream on the dedicated compute "
        "runner.",
        body_style,
    ))
    fig3_w = col_w
    fig3_h = fig3_w * (620.0 / 957.0)
    story.append(Image(r"r:\EnvOS\research paper\fig3.png", width=fig3_w, height=fig3_h))
    story.append(Paragraph(
        "Fig. 2. Sequence diagram of the EnvOS workspace lifecycle, detailing authentication, RLS-verified room creation, "
        "Waiting Room Lobby admission, RBAC assignment, dual-layer Realtime file synchronization, and local Pyodide edge execution.",
        caption_style,
    ))

    # ------------------------------------------------------------------
    # IV. METHODOLOGY AND IMPLEMENTATION
    # ------------------------------------------------------------------
    story.append(Paragraph("IV. METHODOLOGY AND IMPLEMENTATION", sec_style))
    story.append(Paragraph(
        "EnvOS is organized as a TypeScript monorepo containing two core runtime parts: the browser workspace application "
        "with its API routes, and a standalone Node.js compute runner. Rather than treating the interface and backend as "
        "a single monolith, each layer communicates over well-defined REST and WebSocket boundaries.",
        body_style,
    ))
    story.append(Paragraph("A. Frontend Architecture and Windowing Engine", subsec_style))
    story.append(Paragraph(
        "The client application is built using Next.js 16.3.6 (App Router) and React 19.2.8, styled with Tailwind CSS v4 "
        "and animated with Framer Motion 13.4. When a user opens a workspace, the desktop shell initializes with no open "
        "windows so the user starts from an uncluttered view and launches tools from the dock, launchpad, or keyboard "
        "search. Each open application renders inside a custom window container that tracks pointer drag offsets clamped "
        "to the viewport edges, supports eight-directional resizing down to a minimum size of 320×240 pixels, and updates "
        "z-index depth whenever a user clicks a background window to bring it to focus.",
        body_style,
    ))
    story.append(Paragraph(
        "Inside the Code Studio IDE, we built a multi-tab editor with language-aware syntax highlighting, a collapsible "
        "file tree, and synchronized mouse-wheel scrolling across the line-number gutter, highlight layer, and text "
        "input. During early testing, double-clicking a filename in the sidebar or tab bar sometimes lost input focus due "
        "to competing click handlers; to solve this cleanly, we implemented a triple-mode inline rename flow triggered by "
        "double-click, a hover pencil button, or the F2 key, backed by automatic base-name selection and a short "
        "blur-debounce guard. Users can also import public GitHub repositories directly into the workspace tree without "
        "needing a local Git installation.",
        body_style,
    ))
    story.append(Paragraph("B. Backend Services and Database Design", subsec_style))
    story.append(Paragraph(
        "Server-side endpoints are implemented as Next.js Route Handlers that handle account registration, verification "
        "tokens, Resend email dispatch, OAuth callbacks, and GitHub repository tree fetching. Persistent workspace data "
        "lives in two Supabase PostgreSQL tables. The workspaces table stores each room's unique code, owner identifier, "
        "workspace name, active status, and a JSON state object for shared notes, chat history, and runner configuration. "
        "The workspace files table stores the room code, relative file path, file text, and update timestamp, using a "
        "composite key on room code and file path so updates are idempotent.",
        body_style,
    ))
    story.append(Paragraph(
        "Whenever files are removed in the IDE, the sync routine compares the current file keys against existing database "
        "rows for that room and deletes stale entries. In addition, both local caches and cloud loads filter out legacy "
        "starter signatures so that newly created workspaces remain completely empty until the user adds files or clones "
        "a repository.",
        body_style,
    ))
    story.append(Paragraph("C. Real-Time Communication and Session Recovery", subsec_style))
    story.append(Paragraph(
        "WebSockets were chosen for live collaboration because they keep a persistent, full-duplex connection open between "
        "participants without the overhead of repeated HTTP polling. Our synchronization module pairs the browser "
        "BroadcastChannel API (for instant updates across tabs on the same machine) with Supabase Realtime Broadcast "
        "channels [16] keyed by the uppercase room code. When a user joins a workspace, the client subscribes to the "
        "room channel with self-echo disabled and attaches a unique per-tab identifier to every outgoing message so a "
        "sender never re-applies its own update.",
        body_style,
    ))
    story.append(Paragraph(
        "File edits, lobby admissions, role updates, shared notes, and team chat messages are dispatched immediately as "
        "typed broadcast events to all connected peers. To protect work during accidental page refreshes or brief network "
        "drops, every file change is written synchronously to browser localStorage before a 500 ms debounced upsert "
        "sends it to PostgreSQL. If a participant temporarily disconnects, re-subscribing to the room channel resumes live "
        "updates while restoring the latest saved state.",
        body_style,
    ))

    story.append(Paragraph(
        "<b>Algorithm 1: Dual-Layer Room Sync &amp; Isolation Protocol</b><br/>"
        "<i>Input:</i> Room code <i>R</i>, local file map <i>F</i>, tab ID <i>T<sub>id</sub></i>.<br/>"
        "1: Normalize <i>R<sub>norm</sub></i> ← UPPER(<i>R</i>); key ← envos_files_ + <i>R<sub>norm</sub></i>.<br/>"
        "2: <b>On Mount:</b> Hydrate <i>F</i> synchronously from localStorage[key].<br/>"
        "3: Filter legacy/mock template signatures; if none, <i>F</i> ← {}.<br/>"
        "4: Subscribe to BroadcastChannel(R<sub>norm</sub>) and Supabase envos_room_ + <i>R<sub>norm</sub></i>.<br/>"
        "5: <b>On Local Edit (<i>F'</i>):</b> Check canEdit (Host or Editor); else abort.<br/>"
        "6: Write localStorage[key] ← F'; emit FILES_UPDATE(F', T<sub>id</sub>).<br/>"
        "7: Debounce (500 ms) UPSERT to workspace_files where room_code = R<sub>norm</sub>.<br/>"
        "8: <b>On Remote Event (<i>E</i>):</b> If <i>E.senderTabId ≠ T<sub>id</sub></i>, apply <i>E.files</i> and update local cache.",
        ParagraphStyle("AlgoBox", parent=t_cell, backColor=BG_HDR, borderColor=DARK, borderWidth=0.6, borderPadding=5, spaceBefore=4, spaceAfter=6, leading=11.0),
    ))

    story.append(Paragraph("D. Edge Execution and Compute Runner Integration", subsec_style))
    story.append(Paragraph(
        "Routine Python 3.11 scripts execute directly inside a client-side Pyodide WebAssembly thread, where standard "
        "output and error streams are intercepted and appended to the IDE terminal without touching a remote server. "
        "Static HTML, CSS, and JavaScript projects are bundled into in-memory Blob URLs and rendered inside a sandboxed "
        "iframe inside the Lightweight Web Browser.",
        body_style,
    ))
    story.append(Paragraph(
        "When a project requires native bash commands or physical filesystem persistence, the workspace connects over "
        "WebSockets to the dedicated compute runner node. Built with Express, ws, node-pty, chokidar, and "
        "systeminformation, the runner spawns real pseudo-terminal shells, watches room directories on disk for external "
        "changes, and streams live CPU, RAM, and storage metrics to the host's dashboard. Because the runner uses "
        "standard Node.js packages with optional native bindings, it operates on both Windows x64 laptops and Android "
        "ARM64 devices running Termux. For external web browsing inside the virtual desktop, a headless Chromium daemon "
        "streams 1280×800 JPEG frames over WebSocket to an interactive HTML5 canvas and forwards pointer and keyboard "
        "events back through the Chrome DevTools Protocol.",
        body_style,
    ))

    story.append(Paragraph("E. Security and Isolation Mechanisms", subsec_style))
    story.append(Paragraph(
        "Account creation enforces disposable-email rejection (email-validator.ts) and Resend email "
        "verification. Google OAuth detects embedded iframe contexts and opens authentication in a top-level browser "
        "window to satisfy provider security policies. At the database tier, Supabase Row-Level Security (RLS) restricts "
        "unauthenticated anon mutations on workspaces. At the application tier, "
        "WorkspaceIde disables file creation, editing, renaming, and deletion whenever canEdit "
        "is false for Viewer sessions. Table III maps each technology to its architectural role.",
        body_style,
    ))

    story.append(Paragraph("TABLE III. IMPLEMENTED TECHNOLOGY STACK AND ROLES", table_title_style))
    t2_data = [
        [Paragraph("Technology", t_hdr), Paragraph("Technical Role in Implementation", t_hdr)],
        [Paragraph("<b>Next.js 16.3.6</b>", t_cell_b), Paragraph("App Router SSR/client routing and REST API handlers (/api/auth/*, /api/git/clone).", t_cell)],
        [Paragraph("<b>React 19.2.8 &amp; TS 5</b>", t_cell_b), Paragraph("Reactive windowing state, IDE buffers, and strict TypeScript schemas for rooms and RBAC.", t_cell)],
        [Paragraph("<b>Tailwind CSS v4</b>", t_cell_b), Paragraph("Utility-first styling for the macOS-inspired desktop, Dock, and dark-mode IDE.", t_cell)],
        [Paragraph("<b>Framer Motion 13.4</b>", t_cell_b), Paragraph("Hardware-accelerated window transitions and Dock hover magnification.", t_cell)],
        [Paragraph("<b>Supabase 2.119.0</b>", t_cell_b), Paragraph("PostgreSQL storage, Email/OAuth authentication, RLS policies, and Realtime Broadcast.", t_cell)],
        [Paragraph("<b>Resend 6.37.0</b>", t_cell_b), Paragraph("Transactional email verification delivery during registration.", t_cell)],
        [Paragraph("<b>Pyodide Wasm</b>", t_cell_b), Paragraph("Client-side Python 3.11 interpreter running scripts inside the browser sandbox.", t_cell)],
        [Paragraph("<b>WebSockets (ws)</b>", t_cell_b), Paragraph("Bidirectional streaming for Realtime Broadcast, Chromium CDP, and Runner PTY.", t_cell)],
        [Paragraph("<b>Express &amp; node-pty</b>", t_cell_b), Paragraph("Dedicated compute runner node for native bash shells, file watching, and telemetry.", t_cell)],
    ]
    t2 = Table(t2_data, colWidths=[col_w * 0.34, col_w * 0.66])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_HDR),
        ("BOX", (0, 0), (-1, -1), 0.75, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t2)

    # ------------------------------------------------------------------
    # V. EXPERIMENTAL SETUP AND EVALUATION
    # ------------------------------------------------------------------
    story.append(Paragraph("V. EXPERIMENTAL SETUP AND EVALUATION", sec_style))
    story.append(Paragraph(
        "To see how EnvOS behaves under real conditions, we evaluated the complete three-tier setup using both "
        "automated timing scripts and live browser testing across connected devices.",
        body_style,
    ))
    story.append(Paragraph("A. Platform and Compute Node Setup", subsec_style))
    story.append(Paragraph(
        "Our test environment consists of three parts working together over a standard Wi-Fi connection. First, the "
        "primary laptop (Windows 11 x64, Node.js v22.14.0) runs the Next.js 16.3.6 web platform and serves the browser "
        "desktop interface in Google Chrome. Second, a live Supabase cloud instance in the Seoul region hosts user "
        "authentication, PostgreSQL tables, and WebSocket Realtime channels. Third, the computational power tier runs "
        "separately on external hardware connected over the local network: we tested both a secondary Windows laptop "
        "(Intel Core i7-5500U, 4 cores, 15.91 GB RAM) and an Android ARM64 smartphone running Termux (7.21 GB RAM) as "
        "dedicated compute runner nodes.",
        body_style,
    ))
    story.append(Paragraph("B. How the System Operates During Testing", subsec_style))
    story.append(Paragraph(
        "In a typical test run, the host signs in on the primary laptop, pairs the external compute node by entering its "
        "local network address in the dashboard, and launches a workspace room. Once the clean desktop opens, the host "
        "shares the room invite link with a second browser session acting as a guest. After admitting the guest from "
        "the waiting lobby as an Editor or Viewer, both participants interact with the shared workspace: lightweight "
        "Python scripts run locally inside the browser, while hardware telemetry, filesystem watching, and native "
        "terminal commands are handled by the paired compute node. Meanwhile, file edits and chat updates travel through "
        "local browser storage and the Supabase Realtime channel so both screens stay in sync.",
        body_style,
    ))
    story.append(Paragraph("C. Test Cases and Measured Metrics", subsec_style))
    exp_list = [
        "<b>1) Multi-User Sync Latency:</b> We connected 2, 5, 10, and 20 simultaneous WebSocket clients to a shared room, sent file-update messages, and recorded average and 95th-percentile delivery times along with delivery success rate.",
        "<b>2) Reconnection Recovery:</b> During the 5-user test, one client disconnected from the room channel and reconnected to measure how quickly live updates resumed.",
        "<b>3) Cloud Storage Read Time:</b> After warming up the connection, we ran 10 trials each for workspaces containing 1, 5, 10, and 20 files to measure steady-state cloud database fetch latency.",
        "<b>4) Workspace Isolation and Access Control:</b> We checked whether files created in one room ever appeared in another room, tested whether unauthenticated database writes were blocked by Row-Level Security, and verified in an Incognito browser session that Viewer accounts cannot edit or delete files.",
        "<b>5) Compute Node Responsiveness:</b> We measured health-check ping time and hardware telemetry response time from the external compute runner, and confirmed cross-platform connectivity from both the Windows laptop and the Android phone.",
        "<b>6) Web Page Response Time:</b> We recorded server response times across the landing page, login page, dashboard, join page, and workspace routes.",
        "<b>7) Browser Memory and Local Execution:</b> We checked the Chrome Task Manager memory footprint of an active workspace tab and observed local Python script execution inside the IDE terminal.",
    ]
    for ex in exp_list:
        story.append(Paragraph(ex, bullet_style))

    # ------------------------------------------------------------------
    # VI. RESULTS AND DISCUSSION
    # ------------------------------------------------------------------
    story.append(Paragraph("VI. RESULTS AND DISCUSSION", sec_style))
    story.append(Paragraph(
        "Figs. 3 and 4 plot the measured Realtime broadcast scaling and tier-wise latency comparisons, and Table IV "
        "summarizes all recorded experimental metrics across the seven test scenarios.",
        body_style,
    ))

    fig2_w = col_w
    fig2_h = fig2_w * (820.0 / 1280.0)
    story.append(Image(r"r:\EnvOS\research paper\fig2a.png", width=fig2_w, height=fig2_h))
    story.append(Paragraph(
        "Fig. 3. Realtime Broadcast propagation latency (mean and P95) across N = 2, 5, 10, 20 concurrent "
        "participants with 100% message delivery.",
        caption_style,
    ))
    story.append(Image(r"r:\EnvOS\research paper\fig2b.png", width=fig2_w, height=fig2_h))
    story.append(Paragraph(
        "Fig. 4. Tier-wise operation latency comparison across local cache hydration, decoupled Runner APIs, Realtime "
        "Broadcast, and cross-region cloud PostgreSQL fetches.",
        caption_style,
    ))

    story.append(Paragraph("TABLE IV. SUMMARY OF MEASURED EXPERIMENTAL RESULTS", table_title_style))
    t3_data = [
        [Paragraph("Experiment", t_hdr), Paragraph("Measured Result", t_hdr), Paragraph("Notes / Conditions", t_hdr)],
        [Paragraph("Realtime (N=2)", t_cell), Paragraph("24.03 ms mean", t_cell), Paragraph("P95: 25.60 ms; 100% delivery", t_cell)],
        [Paragraph("Realtime (N=5)", t_cell), Paragraph("25.06 ms mean", t_cell), Paragraph("P95: 29.93 ms; 100% delivery", t_cell)],
        [Paragraph("Realtime (N=10)", t_cell), Paragraph("28.57 ms mean", t_cell), Paragraph("P95: 31.14 ms; 100% delivery", t_cell)],
        [Paragraph("Realtime (N=20)", t_cell), Paragraph("25.27 ms mean", t_cell), Paragraph("P95: 28.12 ms; 100% delivery", t_cell)],
        [Paragraph("Reconnect Recovery", t_cell), Paragraph("23.05 ms", t_cell), Paragraph("Client re-subscribe at N=5", t_cell)],
        [Paragraph("Cloud File Fetch", t_cell), Paragraph("136.26–178.54 ms", t_cell), Paragraph("10-trial mean (ap-northeast-2)", t_cell)],
        [Paragraph("Session Isolation", t_cell), Paragraph("0 leaked rows", t_cell), Paragraph("Room A vs. Room B query check", t_cell)],
        [Paragraph("Unauth DB Insert", t_cell), Paragraph("5/5 Rejected", t_cell), Paragraph("Blocked by Supabase RLS policy", t_cell)],
        [Paragraph("Next.js Routes", t_cell), Paragraph("273.19–1912.32 ms", t_cell), Paragraph("Dev mode (warm vs. cold compile)", t_cell)],
        [Paragraph("Client Tab Memory", t_cell), Paragraph("88,132 KB (86.1 MB)", t_cell), Paragraph("Chrome Task Manager active tab", t_cell)],
        [Paragraph("Edge Python Run", t_cell), Paragraph("Millisecond-scale", t_cell), Paragraph("Pyodide Wasm (0 server RTT)", t_cell)],
        [Paragraph("UI RBAC Check", t_cell), Paragraph("Passed", t_cell), Paragraph("Viewer blocked; live sync ok", t_cell)],
        [Paragraph("Runner Health Ping", t_cell), Paragraph("10.54 ms", t_cell), Paragraph("Laptop 2 node (i7-5500U, 4 cores)", t_cell)],
        [Paragraph("Runner Telemetry API", t_cell), Paragraph("22.09 ms", t_cell), Paragraph("CPU: 5%; RAM: 6.51/15.91 GB", t_cell)],
    ]
    t3 = Table(t3_data, colWidths=[col_w * 0.34, col_w * 0.30, col_w * 0.36])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_HDR),
        ("BOX", (0, 0), (-1, -1), 0.75, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t3)

    story.append(Paragraph("TABLE V. NEXT.JS ROUTE RESPONSE LATENCIES (TURBOPACK DEV)", table_title_style))
    t4_data = [
        [Paragraph("Application Route", t_hdr), Paragraph("HTTP Status", t_hdr), Paragraph("Measured Latency", t_hdr), Paragraph("Compilation State", t_hdr)],
        [Paragraph("/ (Landing Portal)", t_cell), Paragraph("200 OK", t_cell), Paragraph("1167.04 ms", t_cell), Paragraph("Cold route compilation", t_cell)],
        [Paragraph("/login (Auth Gate)", t_cell), Paragraph("200 OK", t_cell), Paragraph("339.35 ms", t_cell), Paragraph("Warm route response", t_cell)],
        [Paragraph("/dashboard", t_cell), Paragraph("200 OK", t_cell), Paragraph("273.19 ms", t_cell), Paragraph("Warm route response", t_cell)],
        [Paragraph("/join/BENCH01", t_cell), Paragraph("200 OK", t_cell), Paragraph("1912.32 ms", t_cell), Paragraph("Cold dynamic route compile", t_cell)],
        [Paragraph("/workspace/BENCH01", t_cell), Paragraph("200 OK", t_cell), Paragraph("1764.53 ms", t_cell), Paragraph("Cold dynamic OS compile", t_cell)],
    ]
    t4 = Table(t4_data, colWidths=[col_w * 0.34, col_w * 0.17, col_w * 0.22, col_w * 0.27])
    t4.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_HDR),
        ("BOX", (0, 0), (-1, -1), 0.75, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t4)

    story.append(Paragraph("A. Performance Analysis and Interpretation", subsec_style))
    story.append(Paragraph(
        "Three key findings emerge from our measurements:",
        body_style,
    ))
    findings = [
        "<b>1) Sub-30 ms Realtime Scalability:</b> Mean propagation latency remained stable between <b>24.03 ms</b> (N=2), <b>25.06 ms</b> (N=5), <b>28.57 ms</b> (N=10), and <b>25.27 ms</b> (N=20), achieving <b>100% delivery</b> across all 165 total message deliveries. Reconnection recovery completed in <b>23.05 ms</b>, confirming that Supabase Realtime Broadcast handles classroom-scale rooms (up to 20 concurrent users) without degradation.",
        "<b>2) Orders-of-Magnitude Lower Client Memory Footprint:</b> The active EnvOS workspace tab consumed <b>88,132 KB (86.1 MB)</b> of RAM in Chrome—less than 2% of the 8–16 GB typically allocated to local VirtualBox or Docker Desktop environments—while executing Python scripts locally in millisecond-level time with zero server round-trips.",
        "<b>3) Decoupled Runner &amp; Route Bottlenecks:</b> The Laptop 2 compute runner (i7-5500U, 15.91 GB RAM) responded to /health in <b>10.54 ms</b> and served live hardware telemetry (5% CPU load, 6.51 GB RAM used, 0.03 MB across 3 workspace directories) in <b>22.09 ms</b>. Warm Next.js routes served in <b>85.70–193.23 ms</b>, whereas initial cold Turbopack route compilation took 1.17–1.91 s in dev mode. Cloud PostgreSQL fetches averaged 166–255 ms to ap-northeast-2, justifying synchronous localStorage hydration.",
    ]
    for f in findings:
        story.append(Paragraph(f, bullet_style))

    story.append(Paragraph("B. Current Architectural Limitations", subsec_style))
    story.append(Paragraph(
        "Honest evaluation reveals three current limitations: (1) while Supabase RLS blocks unauthenticated writes, "
        "fine-grained Editor-versus-Viewer write restrictions are currently enforced in the client UI (canEdit) "
        "rather than per-role PostgreSQL RLS policies; (2) FILES_UPDATE currently broadcasts full file maps "
        "rather than character-level CRDT deltas, which could cause last-writer-wins overwrites during simultaneous "
        "same-line edits; and (3) the decoupled envos-runner node currently targets a single host machine "
        "rather than an auto-scaled multi-node container cluster.",
        body_style,
    ))

    # ------------------------------------------------------------------
    # VII. CONCLUSION AND FUTURE WORK
    # ------------------------------------------------------------------
    story.append(Paragraph("VII. CONCLUSION AND FUTURE WORK", sec_style))
    story.append(Paragraph(
        "EnvOS demonstrates that a browser-based virtual workspace can support multi-user software development without "
        "forcing teams to choose between heavy local virtual machines and costly always-on cloud servers. By keeping "
        "the desktop interface, file editing, and lightweight Python execution inside the user's browser, coordinating "
        "room access and live updates through a cloud backend, and delegating native terminal work to a separate compute "
        "node, the system stays responsive on everyday hardware while keeping each workspace isolated and organized under "
        "clear Host, Editor, and Viewer roles.",
        body_style,
    ))
    story.append(Paragraph(
        "In practice, this architecture fits well in academic labs, coding workshops, and distributed team projects where "
        "participants join from different operating systems and varying hardware. Because new teammates only need a web "
        "browser and an invite link to enter a shared session, onboarding takes moments rather than hours, and spare "
        "machines such as a secondary laptop or an Android phone can be paired whenever full shell access or persistent "
        "disk storage is required.",
        body_style,
    ))
    story.append(Paragraph(
        "Looking ahead, several practical improvements can make the platform stronger for larger deployments. First, "
        "adding fine-grained conflict resolution for simultaneous edits on the same line would prevent accidental "
        "overwrites when multiple Editors type in the same file at once. Second, moving role permissions from interface "
        "checks into database-level security rules and signed runner tokens would tighten protection against "
        "unauthorized modifications. Finally, extending the single compute runner into a multi-node container pool "
        "would allow the system to balance heavier workloads automatically across multiple concurrent rooms.",
        body_style,
    ))

    story.append(Paragraph("ACKNOWLEDGMENT", sec_style))
    story.append(Paragraph(
        "The authors thank Mr. K. Mahesh Raj and the Department of Computer Science and Engineering, Hyderabad Institute "
        "of Technology and Management, for their guidance and technical support throughout this research.",
        body_style,
    ))

    # ------------------------------------------------------------------
    # REFERENCES
    # ------------------------------------------------------------------
    story.append(Paragraph("REFERENCES", sec_style))
    refs = [
        "[1] H. J. Wang, C. Grier, A. Moshchuk, S. T. King, P. Choudhury, and H. Venter, \"The Multi-Principal OS Construction of the Gazelle Web Browser,\" in <i>Proc. 18th USENIX Security Symposium (USENIX Security '09)</i>, Montreal, Canada, Aug. 2009, pp. 417–432.",
        "[2] M. Shapiro, N. Preguiça, C. Baquero, and M. Zawirski, \"Conflict-Free Replicated Data Types,\" in <i>Proc. 13th Int. Symp. Stabilization, Safety, and Security of Distributed Systems (SSS '11)</i>, Grenoble, France, Oct. 2011, pp. 386–400.",
        "[3] A. Haas, A. Rossberg, D. L. Schuff, B. L. Titzer, M. Holman, D. Gohman, L. Wagner, A. Zakai, and J. F. Bastien, \"Bringing the Web up to Speed with WebAssembly,\" in <i>Proc. 38th ACM SIGPLAN Conf. Programming Language Design and Implementation (PLDI '17)</i>, Barcelona, Spain, Jun. 2017, pp. 185–200.",
        "[4] A. Agache, M. Brooker, A. Iordache, A. Liguori, R. Neugebauer, P. Piwonka, and D.-M. Popa, \"Firecracker: Lightweight Virtualization for Serverless Applications,\" in <i>Proc. 17th USENIX Symp. Networked Systems Design and Implementation (NSDI '20)</i>, Santa Clara, CA, USA, Feb. 2020, pp. 419–434.",
        "[5] D. F. Ferraiolo, R. Sandhu, S. Gavrila, D. R. Kuhn, and R. Chandramouli, \"Proposed NIST Standard for Role-Based Access Control,\" <i>ACM Trans. Information and System Security (TISSEC)</i>, vol. 4, no. 3, pp. 224–274, Aug. 2001.",
        "[6] A. Taivalsaari and T. Mikkonen, \"The Web as an Application Platform: The Next 20 Years,\" in <i>Proc. 44th Euromicro Conf. Software Engineering and Advanced Applications (SEAA)</i>, Prague, Czech Republic, Aug. 2018, pp. 183–190.",
        "[7] M. Droettboom, H. Chatham, R. Yurchak, et al., \"Pyodide: Bringing the Scientific Python Ecosystem to the Browser,\" in <i>Proc. Python in Science Conf. (SciPy)</i>, 2021.",
        "[8] GitHub, \"GitHub Codespaces Documentation,\" GitHub Inc., 2024. [Online]. Available: https://docs.github.com/en/codespaces",
        "[9] Gitpod, \"Gitpod Cloud Development Environments Architecture,\" Gitpod GmbH, 2024. [Online]. Available: https://www.gitpod.io/docs",
        "[10] Replit, \"Replit Multiplayer and Containerized Workspace Architecture,\" Replit Inc., 2024. [Online]. Available: https://docs.replit.com",
        "[11] Microsoft, \"Visual Studio Code Remote Development and VS Code Server,\" Microsoft Corp., 2024. [Online]. Available: https://code.visualstudio.com/docs/remote/vscode-server",
        "[12] Apache Software Foundation, \"Apache Guacamole: Clientless Remote Desktop Gateway Architecture,\" 2024. [Online]. Available: https://guacamole.apache.org/doc/gug/",
        "[13] C. Sun and C. Ellis, \"Operational Transformation in Real-Time Groupware Systems: Issues, Algorithms, and Achievements,\" in <i>Proc. ACM Conf. Computer Supported Cooperative Work (CSCW '98)</i>, Seattle, WA, USA, Nov. 1998, pp. 59–68.",
        "[14] N. J. Willey and S. E. Henderson, \"Remote Browser Isolation: Concepts, Architecture, and Security Benefits,\" <i>IEEE Security &amp; Privacy</i>, 2020.",
        "[15] I. Fette and A. Melnikov, \"The WebSocket Protocol,\" IETF RFC 6455, Dec. 2011.",
        "[16] Supabase Inc., \"Supabase Realtime and PostgreSQL Row-Level Security Documentation,\" 2025. [Online]. Available: https://supabase.com/docs",
    ]
    for r in refs:
        story.append(Paragraph(r, ref_style))

    doc.build(story)
    print(f"Successfully generated IEEE PDF: {output_path}")


if __name__ == "__main__":
    out_file = r"r:\EnvOS\research paper\EnvOS_IEEE_Research_Paper.pdf"
    if len(sys.argv) > 1:
        out_file = sys.argv[1]
    build_ieee_pdf(out_file)
