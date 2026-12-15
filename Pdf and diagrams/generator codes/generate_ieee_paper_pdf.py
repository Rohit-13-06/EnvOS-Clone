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
        "<i>Abstract</i>—Cloud-hosted development environments have become essential for distributed software engineering "
        "and computing education. However, existing cloud Integrated Development Environments (IDEs) and virtual desktop "
        "platforms typically provision dedicated server-side containers or virtual machines per user session, resulting in "
        "continuous cloud compute costs, cold-start provisioning delays, and interactive latency during routine code "
        "execution. Conversely, local desktop hypervisors require 8 to 16 GB of host memory and suffer from environment "
        "drift across collaborators. This paper presents EnvOS, a browser-native, role-based collaborative cloud workspace "
        "that decouples presentation and lightweight edge execution from heavy backend compute. EnvOS combines a "
        "multi-window web desktop shell, a multi-tab Code Studio IDE, an in-browser WebAssembly Python 3.11 runtime "
        "(Pyodide), room-isolated state persistence, and a hybrid real-time synchronization layer backed by Supabase "
        "Realtime Broadcast and PostgreSQL Row-Level Security (RLS). Host-governed Waiting Room admission and a "
        "three-tier Role-Based Access Control (RBAC) model (Host, Editor, Viewer) regulate collaborative actions while "
        "isolating workspace storage per room code. Experimental evaluation on a live deployment demonstrates 100 percent "
        "message delivery across 2 to 20 concurrent participants with mean broadcast latencies between 24.03 ms and "
        "28.57 ms, reconnection recovery in 23.05 ms, zero cross-room file leakage, millisecond-level local Python "
        "execution, and a client browser memory footprint of 88,132 KB (86.1 MB).",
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
        "The rapid adoption of remote software engineering, distributed hackathons, and cloud-based computer science "
        "instruction has created strong demand for shared computing environments accessible directly through a standard "
        "web browser. Traditional desktop-based development workflows require each developer to manually install language "
        "runtimes, compilers, package managers, and system libraries on their local operating system. Subtle differences "
        "in host OS versions, environment variables, and dependency trees frequently cause configuration drift, slowing "
        "down team onboarding and collaborative debugging.",
        body_style,
    ))
    story.append(Paragraph(
        "While local virtualization tools such as VirtualBox and Docker Desktop standardize runtime dependencies, they "
        "impose heavy hardware requirements—often consuming 8–16 GB of host RAM and substantial CPU cycles—making them "
        "impractical on low-specification laptops or Chromebooks. Furthermore, local workspaces are inherently single-user: "
        "sharing an active coding session, terminal output, and live application preview with remote teammates typically "
        "requires stitching together separate screen-sharing, chat, and version-control tools without unified access "
        "governance or per-session resource isolation.",
        body_style,
    ))
    story.append(Paragraph(
        "To overcome local hardware limits, cloud-hosted development platforms (such as cloud IDEs and remote virtual "
        "desktops) shift execution onto remote servers. However, provisioning an isolated cloud container or virtual "
        "machine for every active participant introduces continuous infrastructure costs, multi-second cold-start delays, "
        "and unnecessary network round-trip latency even for trivial script executions or HTML/CSS previews. Moreover, "
        "managing fine-grained collaborative permissions—allowing a host to admit participants, distinguish between editors "
        "and read-only viewers, and prevent cross-workspace data leakage—remains an architectural challenge.",
        body_style,
    ))
    story.append(Paragraph(
        "This paper investigates the following research question: <i>How can a browser-accessible virtual computing "
        "environment enable multiple users to collaborate within a shared workspace while maintaining controlled role-based "
        "access, strict session isolation, and low resource utilization?</i>",
        body_style,
    ))
    story.append(Paragraph(
        "To address this question, we design, implement, and evaluate <b>EnvOS</b> (Environment Operating System), a "
        "role-based collaborative cloud workspace built on a <b>hybrid cloud–edge architecture</b>. Our work makes four "
        "specific technical contributions:",
        body_style,
    ))
    contributions = [
        "<b>1) Decoupled Hybrid Cloud–Edge Execution:</b> We offload routine Python 3.11 execution to a client-side WebAssembly runtime (Pyodide) and compile web previews into in-memory <code>Blob</code> URLs, eliminating cloud VM costs and server round-trip latency for lightweight workloads while reserving an optional Node.js compute runner for native pseudo-terminal tasks.",
        "<b>2) Room-Isolated Multi-User Lifecycle and RBAC:</b> We implement a structured workspace lifecycle featuring 8-character room codes (<code>ws_XXXXXX</code>), Waiting Room Lobby admission, strict per-room storage segregation, and a three-tier RBAC matrix (Host, Editor, Viewer).",
        "<b>3) Dual-Layer Persistence and Cross-Device Realtime Sync:</b> We combine synchronous <code>localStorage</code> hydration with cross-device Supabase Realtime Broadcast channels, debounced PostgreSQL persistence, and database-level Row-Level Security (RLS).",
        "<b>4) Empirical Evaluation Under Concurrent Load:</b> We conduct reproducible experiments measuring Realtime broadcast scaling from 2 to 20 concurrent participants, reconnection recovery, cloud hydration latency, RLS enforcement, room isolation, and client memory footprint.",
    ]
    for c in contributions:
        story.append(Paragraph(c, bullet_style))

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
        "browser-OS concepts to mount movable, resizable virtual application windows (<code>MacWindow</code>) and an "
        "application launcher (<code>MacDock</code>) inside a single browser viewport.",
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
        [Paragraph("<b>EnvOS (Ours)</b>", t_cell_b), Paragraph("<b>Wasm Edge + Opt. Runner</b>", t_cell_b), Paragraph("<b>Lobby + 3-Tier RBAC</b>", t_cell_b), Paragraph("<b>UI-enforced RBAC; snapshot sync</b>", t_cell_b)],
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
        "EnvOS is designed as a three-tier architecture that separates client presentation and edge compute from cloud "
        "state management and optional native process execution, as illustrated in Fig. 1.",
        body_style,
    ))

    # Fig 1
    fig1_w = col_w
    fig1_h = fig1_w * (1500.0 / 2400.0)
    story.append(Image(r"r:\EnvOS\research paper\fig1.png", width=fig1_w, height=fig1_h))
    story.append(Paragraph(
        "Fig. 1. EnvOS Three-Tier Hybrid Cloud–Edge Virtual Workspace Architecture, showing Tier 1 (Client Presentation "
        "and Pyodide Edge Execution), Tier 2 (Supabase Cloud Control Plane and Realtime Sync), and Tier 3 (Optional "
        "Decoupled Compute Runner and Chromium CDP Daemon).",
        caption_style,
    ))

    story.append(Paragraph("A. Tier 1: Client Presentation and Edge Execution", subsec_style))
    story.append(Paragraph(
        "Tier 1 executes inside any modern web browser without local SDKs. Upon entering a workspace, EnvOS boots to a "
        "clean virtual desktop shell containing a top menu bar, Spotlight search (<code>Ctrl+K</code>), Launchpad, and an "
        "animated <code>MacDock</code>. No application windows are forced open automatically; users explicitly launch tools—"
        "such as the <b>Code Studio IDE</b>, <b>Lightweight Browser</b>, <b>Finder File Explorer</b>, <b>Collaborative Notes</b>, "
        "<b>Team Messages</b>, or <b>Settings</b>—inside draggable, edge-resizable <code>MacWindow</code> containers.",
        body_style,
    ))
    story.append(Paragraph(
        "To minimize server load, Tier 1 executes routine Python 3.11 scripts locally via Pyodide WebAssembly and evaluates "
        "JavaScript snippets directly in the browser, piping standard output and errors into the integrated terminal panel. "
        "Web projects authored in the IDE compile into in-memory <code>Blob</code> URLs and render inside a sandboxed "
        "iframe without requiring open server ports.",
        body_style,
    ))

    story.append(Paragraph("B. Tier 2: Cloud Control Plane and Access Governance", subsec_style))
    story.append(Paragraph(
        "Tier 2 manages user identity, workspace metadata, room admission, and cross-device synchronization via Supabase:",
        body_style,
    ))
    tier2_items = [
        "• <b>Authentication and Onboarding:</b> Users register or log in via email/password or Google OAuth. Registration filters disposable domains and dispatches transactional verification links via Resend.",
        "• <b>Workspace Lifecycle and Joining:</b> Authenticated hosts create named workspaces assigned unique 8-character room codes (<code>ws_XXXXXX</code>) and shareable invite URLs (<code>/join/[roomCode]</code>).",
        "• <b>Host/Participant Roles and RBAC:</b> Incoming collaborators enter a Waiting Room Lobby until admitted by the Host under one of three roles: <b>Host</b> (full administration, admission, deletion, role assignment), <b>Editor</b> (code creation, editing, renaming, execution), or <b>Viewer</b> (read-only code inspection, chat, and notes observation).",
        "• <b>Session Isolation:</b> All local caches (<code>envos_files_${roomCode}</code>) and PostgreSQL queries (<code>workspace_files</code>) are strictly keyed by normalized room code. Newly initialized rooms start empty (<code>{}</code>) to prevent code leakage across sessions.",
    ]
    for item in tier2_items:
        story.append(Paragraph(item, bullet_style))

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

    story.append(Paragraph("C. Tier 3: Optional Compute Runner and CDP Daemon", subsec_style))
    story.append(Paragraph(
        "For workloads requiring native OS bash shells or full external web rendering, Tier 1 connects over WebSockets [15] "
        "to two decoupled Node.js daemons: (1) the <b>EnvOS Compute Runner</b> (<code>ws://host:5000/stream</code>), an "
        "Express and WebSocket server managing <code>node-pty</code> pseudo-terminals, <code>chokidar</code> disk watchers, "
        "and hardware telemetry via <code>systeminformation</code>; and (2) the <b>Chromium CDP Daemon</b>, a headless "
        "Chrome/Edge bridge streaming 1280×800 JPEG viewport frames over WebSocket (<code>ws://localhost:9224</code>) to an "
        "HTML5 canvas while forwarding mouse and keyboard events via the Chrome DevTools Protocol.",
        body_style,
    ))

    story.append(Paragraph("D. Workspace Creation, Joining, and Sync Workflow", subsec_style))
    story.append(Paragraph(
        "Fig. 3 illustrates the end-to-end collaborative lifecycle from authentication and lobby admission to real-time "
        "file broadcasting and edge execution.",
        body_style,
    ))
    fig3_w = col_w
    fig3_h = fig3_w * (1280.0 / 2400.0)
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
        "EnvOS is implemented as a modular TypeScript monorepo consisting of <code>Website/</code> (Next.js frontend and "
        "API routes), <code>runner/</code> (Node.js compute node), and <code>docs/</code> (Fumadocs documentation portal).",
        body_style,
    ))
    story.append(Paragraph("A. Frontend Architecture and Windowing Engine", subsec_style))
    story.append(Paragraph(
        "The presentation tier is built with Next.js 16.3.6 (App Router) and React 19.2.8. Each virtual application is "
        "wrapped in <code>MacWindow</code>, which tracks pointer drag coordinates clamped to viewport boundaries, "
        "8-directional resize bounds (minimum 320×240 px), and z-index focus stacking. Inside <code>WorkspaceIde</code>, "
        "we implemented a multi-tab code editor with syntax highlighting, gutter-synchronized mouse-wheel scrolling, "
        "GitHub public repository ingestion (<code>/api/git/clone</code>), and a triple-mode inline file-renaming engine "
        "(double-click, hover pencil trigger, and <code>F2</code>) with a blur debounce guard to prevent focus collisions.",
        body_style,
    ))
    story.append(Paragraph("B. Backend Architecture and Database Schema", subsec_style))
    story.append(Paragraph(
        "Backend REST endpoints are implemented as Next.js Route Handlers: <code>/api/auth/register</code>, "
        "<code>/api/auth/verify</code>, <code>/api/auth/resend</code>, and <code>/api/auth/callback</code> manage user "
        "onboarding, token verification, and OAuth callbacks, while <code>/api/git/clone</code> fetches public repository "
        "trees via the GitHub REST API without requiring local Git binaries. Persistent state is stored in two Supabase "
        "PostgreSQL tables: <code>workspaces</code> (storing <code>room_code</code>, <code>owner_id</code>, "
        "<code>name</code>, <code>status</code>, and JSON <code>os_state</code>) and <code>workspace_files</code> (storing "
        "<code>room_code</code>, <code>file_path</code>, <code>content</code>, and <code>updated_at</code> with a "
        "composite conflict key on <code>(room_code, file_path)</code>).",
        body_style,
    ))
    story.append(Paragraph("C. Real-Time Communication and Reconnect Logic", subsec_style))
    story.append(Paragraph(
        "Real-time collaboration in <code>room-sync.ts</code> is built on WebSockets via Supabase Realtime Broadcast "
        "channels (<code>envos_room_&lt;CODE&gt;</code>) [16] paired with browser <code>BroadcastChannel</code> for "
        "zero-latency same-device tab updates:",
        body_style,
    ))
    rt_steps = [
        "1) <b>Channel Subscription:</b> When entering <code>/workspace/[roomCode]</code>, the client subscribes to <code>envos_room_&lt;CODE&gt;</code> with <code>broadcast: { self: false }</code> and assigns a unique per-tab <code>CLIENT_TAB_ID</code> to prevent echo loops.",
        "2) <b>Event Dispatch:</b> File mutations (<code>FILES_UPDATE</code>), lobby state updates (<code>STATE_UPDATE</code>), collaborator joins (<code>MEMBER_JOIN</code>), notes (<code>NOTES_UPDATE</code>), and chat messages (<code>CHAT_MESSAGE</code>) are broadcast immediately to all subscribed peers.",
        "3) <b>Persistence and Recovery:</b> Local edits write synchronously to <code>localStorage</code> for sub-5 ms reload recovery and debounce (500 ms) to PostgreSQL. If a participant disconnects, re-subscribing to the room channel restores live updates while hydrating the latest persisted files.",
    ]
    for s in rt_steps:
        story.append(Paragraph(s, bullet_style))

    story.append(Paragraph(
        "<b>Algorithm 1: Dual-Layer Room Sync &amp; Isolation Protocol</b><br/>"
        "<i>Input:</i> Room code <i>R</i>, local file map <i>F</i>, tab ID <i>T<sub>id</sub></i>.<br/>"
        "1: Normalize <i>R<sub>norm</sub></i> ← UPPER(<i>R</i>); key ← <code>envos_files_</code> + <i>R<sub>norm</sub></i>.<br/>"
        "2: <b>On Mount:</b> Hydrate <i>F</i> synchronously from <code>localStorage[key]</code>.<br/>"
        "3: Filter legacy/mock template signatures; if none, <i>F</i> ← <code>{}</code>.<br/>"
        "4: Subscribe to <code>BroadcastChannel(R<sub>norm</sub>)</code> and Supabase <code>envos_room_</code> + <i>R<sub>norm</sub></i>.<br/>"
        "5: <b>On Local Edit (<i>F'</i>):</b> Check <code>canEdit</code> (Host or Editor); else abort.<br/>"
        "6: Write <code>localStorage[key] ← F'</code>; emit <code>FILES_UPDATE(F', T<sub>id</sub>)</code>.<br/>"
        "7: Debounce (500 ms) <code>UPSERT</code> to <code>workspace_files</code> where <code>room_code = R<sub>norm</sub></code>.<br/>"
        "8: <b>On Remote Event (<i>E</i>):</b> If <i>E.senderTabId ≠ T<sub>id</sub></i>, apply <i>E.files</i> and update local cache.",
        ParagraphStyle("AlgoBox", parent=t_cell, backColor=BG_HDR, borderColor=DARK, borderWidth=0.6, borderPadding=5, spaceBefore=4, spaceAfter=6, leading=11.0),
    ))

    story.append(Paragraph("D. Security and Isolation Mechanisms", subsec_style))
    story.append(Paragraph(
        "Account creation enforces disposable-email rejection (<code>email-validator.ts</code>) and Resend email "
        "verification. Google OAuth detects embedded iframe contexts and opens authentication in a top-level browser "
        "window to satisfy provider security policies. At the database tier, Supabase Row-Level Security (RLS) restricts "
        "unauthenticated <code>anon</code> mutations on <code>workspaces</code>. At the application tier, "
        "<code>WorkspaceIde</code> disables file creation, editing, renaming, and deletion whenever <code>canEdit</code> "
        "is false for <code>Viewer</code> sessions. Table III maps each technology to its architectural role.",
        body_style,
    ))

    story.append(Paragraph("TABLE III. IMPLEMENTED TECHNOLOGY STACK AND ROLES", table_title_style))
    t2_data = [
        [Paragraph("Technology", t_hdr), Paragraph("Technical Role in Implementation", t_hdr)],
        [Paragraph("<b>Next.js 16.3.6</b>", t_cell_b), Paragraph("App Router SSR/client routing and REST API handlers (<code>/api/auth/*</code>, <code>/api/git/clone</code>).", t_cell)],
        [Paragraph("<b>React 19.2.8 &amp; TS 5</b>", t_cell_b), Paragraph("Reactive windowing state, IDE buffers, and strict TypeScript schemas for rooms and RBAC.", t_cell)],
        [Paragraph("<b>Tailwind CSS v4</b>", t_cell_b), Paragraph("Utility-first styling for the macOS-inspired desktop, Dock, and dark-mode IDE.", t_cell)],
        [Paragraph("<b>Framer Motion 13.4</b>", t_cell_b), Paragraph("Hardware-accelerated window transitions and Dock hover magnification.", t_cell)],
        [Paragraph("<b>Supabase 2.119.0</b>", t_cell_b), Paragraph("PostgreSQL storage, Email/OAuth authentication, RLS policies, and Realtime Broadcast.", t_cell)],
        [Paragraph("<b>Resend 6.37.0</b>", t_cell_b), Paragraph("Transactional email verification delivery during registration.", t_cell)],
        [Paragraph("<b>Pyodide Wasm</b>", t_cell_b), Paragraph("Browser-edge Python 3.11 interpreter with zero server compute round-trips.", t_cell)],
        [Paragraph("<b>WebSockets (ws)</b>", t_cell_b), Paragraph("Bidirectional streaming for Realtime Broadcast, Chromium CDP, and Runner PTY.", t_cell)],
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
        "To validate EnvOS empirically rather than relying on qualitative claims, we designed seven reproducible "
        "experiments executed against the live deployment.",
        body_style,
    ))
    story.append(Paragraph("A. Hardware and Software Testbed", subsec_style))
    story.append(Paragraph(
        "All measurements were conducted on a Windows 11 x64 workstation running Node.js v22.14.0, Next.js 16.3.6 "
        "(Turbopack development server on <code>http://localhost:3000</code>), Google Chrome, and a live Supabase cloud "
        "instance (<code>ap-northeast-2</code>, Nano compute tier). Automated benchmarks were executed via "
        "<code>run_ieee_benchmarks.mjs</code> using high-resolution <code>performance.now()</code> timers, while client "
        "memory and edge execution checks were observed directly in Chrome Task Manager and the EnvOS IDE.",
        body_style,
    ))
    story.append(Paragraph("B. Test Scenarios and Metrics", subsec_style))
    exp_list = [
        "<b>1) Concurrent Realtime Scaling (<i>N</i> = 2, 5, 10, 20):</b> We instantiated <i>N</i> independent Supabase Realtime WebSocket clients in a shared room, transmitted 5 <code>FILES_UPDATE</code> payloads per group, and measured propagation latency (min, mean, P95, max in ms) and delivery rate (%).",
        "<b>2) Disconnection Recovery:</b> During the <i>N</i> = 5 test, one client unsubscribed from the channel and re-subscribed; we measured time to reach <code>SUBSCRIBED</code> state.",
        "<b>3) Cloud File Fetch Latency:</b> We measured PostgreSQL read latency on <code>workspace_files</code> across workspaces of 1, 5, 10, and 20 files.",
        "<b>4) Room Session Isolation:</b> We queried <code>workspace_files</code> for Room B after populating Room A and verified zero cross-room row leakage.",
        "<b>5) Database Access Control (RLS):</b> We attempted 5 unauthenticated <code>anon</code> <code>INSERT</code> operations into <code>workspaces</code> and verified policy rejection.",
        "<b>6) Next.js Route Response Latency:</b> We measured HTTP status and response time across <code>/</code>, <code>/login</code>, <code>/dashboard</code>, <code>/join/BENCH01</code>, and <code>/workspace/BENCH01</code>.",
        "<b>7) Client Memory, Pyodide Execution, and UI RBAC:</b> We recorded Chrome Task Manager memory usage (<code>Shift+Esc</code>) for the active workspace tab, observed Pyodide Python execution responsiveness, and verified Viewer edit blocking in an Incognito session.",
    ]
    for ex in exp_list:
        story.append(Paragraph(ex, bullet_style))

    # ------------------------------------------------------------------
    # VI. RESULTS AND DISCUSSION
    # ------------------------------------------------------------------
    story.append(Paragraph("VI. RESULTS AND DISCUSSION", sec_style))
    story.append(Paragraph(
        "Fig. 3 plots the measured Realtime broadcast scaling and cloud file fetch latencies, and Table IV summarizes all recorded experimental metrics across the seven test scenarios.",
        body_style,
    ))

    fig2_w = col_w
    fig2_h = fig2_w * (980.0 / 2400.0)
    story.append(Image(r"r:\EnvOS\research paper\fig2.png", width=fig2_w, height=fig2_h))
    story.append(Paragraph(
        "Fig. 3. Measured experimental performance of EnvOS: (a) Realtime Broadcast propagation latency (mean and P95) "
        "across N = 2, 5, 10, 20 concurrent participants with 100% delivery; (b) Supabase PostgreSQL file fetch latency "
        "across 1 to 20 workspace files.",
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
        [Paragraph("Cloud File Fetch", t_cell), Paragraph("144.39–203.68 ms", t_cell), Paragraph("1 to 20 files (ap-northeast-2)", t_cell)],
        [Paragraph("Session Isolation", t_cell), Paragraph("0 leaked rows", t_cell), Paragraph("Room A vs. Room B query check", t_cell)],
        [Paragraph("Unauth DB Insert", t_cell), Paragraph("5/5 Rejected", t_cell), Paragraph("Blocked by Supabase RLS policy", t_cell)],
        [Paragraph("Next.js Routes", t_cell), Paragraph("273.19–1912.32 ms", t_cell), Paragraph("Dev mode (warm vs. cold compile)", t_cell)],
        [Paragraph("Client Tab Memory", t_cell), Paragraph("88,132 KB (86.1 MB)", t_cell), Paragraph("Chrome Task Manager active tab", t_cell)],
        [Paragraph("Edge Python Run", t_cell), Paragraph("Millisecond-scale", t_cell), Paragraph("Pyodide Wasm (0 server RTT)", t_cell)],
        [Paragraph("UI RBAC Check", t_cell), Paragraph("Passed", t_cell), Paragraph("Viewer blocked; live sync ok", t_cell)],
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
        [Paragraph("<code>/</code> (Landing Portal)", t_cell), Paragraph("200 OK", t_cell), Paragraph("1167.04 ms", t_cell), Paragraph("Cold route compilation", t_cell)],
        [Paragraph("<code>/login</code> (Auth Gate)", t_cell), Paragraph("200 OK", t_cell), Paragraph("339.35 ms", t_cell), Paragraph("Warm route response", t_cell)],
        [Paragraph("<code>/dashboard</code>", t_cell), Paragraph("200 OK", t_cell), Paragraph("273.19 ms", t_cell), Paragraph("Warm route response", t_cell)],
        [Paragraph("<code>/join/BENCH01</code>", t_cell), Paragraph("200 OK", t_cell), Paragraph("1912.32 ms", t_cell), Paragraph("Cold dynamic route compile", t_cell)],
        [Paragraph("<code>/workspace/BENCH01</code>", t_cell), Paragraph("200 OK", t_cell), Paragraph("1764.53 ms", t_cell), Paragraph("Cold dynamic OS compile", t_cell)],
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
        "<b>3) Identified Bottlenecks:</b> In Next.js development mode, initial uncompiled dynamic routes (<code>/join/BENCH01</code> at 1912.32 ms and <code>/workspace/BENCH01</code> at 1764.53 ms) were slower than pre-warmed routes (<code>/dashboard</code> at 273.19 ms and <code>/login</code> at 339.35 ms) due to on-demand Turbopack compilation; production builds (<code>next build</code>) eliminate this cold-compile penalty. Additionally, cloud PostgreSQL fetches averaged 144–204 ms due to cross-region RTT to <code>ap-northeast-2</code>, justifying our use of synchronous <code>localStorage</code> hydration for instant reloads.",
    ]
    for f in findings:
        story.append(Paragraph(f, bullet_style))

    story.append(Paragraph("B. Current Architectural Limitations", subsec_style))
    story.append(Paragraph(
        "Honest evaluation reveals three current limitations: (1) while Supabase RLS blocks unauthenticated writes, "
        "fine-grained Editor-versus-Viewer write restrictions are currently enforced in the client UI (<code>canEdit</code>) "
        "rather than per-role PostgreSQL RLS policies; (2) <code>FILES_UPDATE</code> currently broadcasts full file maps "
        "rather than character-level CRDT deltas, which could cause last-writer-wins overwrites during simultaneous "
        "same-line edits; and (3) the optional <code>envos-runner</code> node was halted for single-machine evaluation and "
        "currently targets a single host rather than an auto-scaled container cluster.",
        body_style,
    ))

    # ------------------------------------------------------------------
    # VII. CONCLUSION AND FUTURE WORK
    # ------------------------------------------------------------------
    story.append(Paragraph("VII. CONCLUSION AND FUTURE WORK", sec_style))
    story.append(Paragraph(
        "This paper presented <b>EnvOS</b>, a role-based collaborative cloud workspace built on a hybrid cloud–edge "
        "architecture. By combining a browser-native multi-window desktop shell, client-side Pyodide WebAssembly execution, "
        "room-isolated storage, Waiting Room RBAC governance, and Supabase Realtime Broadcast synchronization, EnvOS "
        "eliminates local toolchain setup and reduces client memory overhead to 86.1 MB while sustaining 24–29 ms "
        "collaborative sync latency up to 20 concurrent users.",
        body_style,
    ))
    story.append(Paragraph(
        "Future work will focus on four concrete extensions: (1) integrating a character-level CRDT engine (such as Yjs) "
        "for conflict-free simultaneous editing on the same line, (2) enforcing cryptographic per-role PostgreSQL RLS and "
        "JWT checks on all workspace and runner mutations, (3) deploying the decoupled <code>envos-runner</code> across "
        "containerized multi-node Docker/Firecracker microVMs for elastic scaling, and (4) evaluating production-compiled "
        "Next.js bundles alongside multi-user runner PTY workloads.",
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
