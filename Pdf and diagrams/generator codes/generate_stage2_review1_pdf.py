import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ----------------------------------------------------------------------
# Register Times New Roman Font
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


# ----------------------------------------------------------------------
# Numbered Canvas for Dynamic "Page X of Y" and Running Header/Footer
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        page_num = self._pageNumber
        self.saveState()

        primary_color = colors.HexColor("#0F172A")    # Deep Slate
        accent_color = colors.HexColor("#0284C7")     # Ocean Cyan
        muted_color = colors.HexColor("#475569")      # Slate Muted
        border_color = colors.HexColor("#CBD5E1")     # Light border

        page_width, page_height = A4
        margin_x = 36
        content_width = page_width - 2 * margin_x

        # Top Header
        self.setStrokeColor(accent_color)
        self.setLineWidth(1.2)
        self.line(margin_x, page_height - 24, margin_x + content_width, page_height - 24)

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(primary_color)
        self.drawString(margin_x, page_height - 19, "Cloud Operating System with Collaborative Virtual Workspace")

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(accent_color)
        self.drawRightString(margin_x + content_width, page_height - 19, "Project Stage 2 — Review 1 | Batch no. 2")

        # Bottom Footer
        self.setStrokeColor(border_color)
        self.setLineWidth(0.75)
        self.line(margin_x, 26, margin_x + content_width, 26)

        self.setFont(FONT_REG, 8.5)
        self.setFillColor(muted_color)
        self.drawString(margin_x, 15, "EnvOS Virtual Workspace Platform")

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(primary_color)
        self.drawRightString(
            margin_x + content_width,
            15,
            f"Page {page_num} of {total_pages}",
        )

        self.restoreState()


def build_pdf(output_filename):
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()

    PRIMARY = "#0F172A"
    ACCENT = "#0284C7"
    TEXT_MAIN = "#1E293B"
    BG_CARD = "#F8FAFC"
    BORDER_LIGHT = "#CBD5E1"

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=18.5,
        leading=21.5,
        textColor=colors.HexColor(PRIMARY),
        alignment=1,
        spaceAfter=3,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=12.5,
        leading=15.0,
        textColor=colors.HexColor(ACCENT),
        alignment=1,
        spaceAfter=8,
    )

    sec_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=14.5,
        leading=17.5,
        textColor=colors.HexColor(PRIMARY),
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True,
    )

    subsec_heading = ParagraphStyle(
        "SubSectionHeading",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=12.0,
        leading=14.8,
        textColor=colors.HexColor(ACCENT),
        spaceBefore=5,
        spaceAfter=2,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=11.6,
        leading=15.0,
        textColor=colors.HexColor(TEXT_MAIN),
        spaceAfter=4,
    )

    bullet_style = ParagraphStyle(
        "BulletDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=11.3,
        leading=14.6,
        textColor=colors.HexColor(TEXT_MAIN),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3,
    )

    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=10.4,
        leading=13.2,
        textColor=colors.HexColor(TEXT_MAIN),
    )

    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=10.4,
        leading=13.2,
        textColor=colors.HexColor(PRIMARY),
    )

    table_cell_header = ParagraphStyle(
        "TableCellHeader",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=10.8,
        leading=13.6,
        textColor=colors.white,
    )

    story = []

    # =========================================================================
    # PAGE 1: TITLE, METADATA, CORE IDEA, STAGE CONTEXT & PLATFORM FLOW
    # =========================================================================
    story.append(Paragraph("Cloud Operating System with Collaborative Virtual Workspace", title_style))
    story.append(Paragraph("Project Stage 2 — First Review Status Report | Batch no. 2", subtitle_style))

    meta_data = [
        [
            Paragraph(
                "<b>Project Title:</b> Cloud Operating System with Collaborative Virtual Workspace<br/>"
                "<b>Batch no. 2</b><br/>"
                "<b>Project Guide:</b> Mr. K Mahesh Raj<br/>"
                "<b>Department:</b> Computer Science &amp; Engineering",
                table_cell,
            ),
            Paragraph(
                "<b>Team Members:</b><br/>"
                "1. <b>S ARYAN KHAN</b> (23E51A05E5)<br/>"
                "2. <b>SRIRAM NEPPALLI</b> (23E51A05J1)<br/>"
                "3. <b>ROHIT YERRARAPU</b> (23E51A05J5)<br/>"
                "4. <b>RAMANCHA KARTHIKEYA</b> (24E55A0518)",
                table_cell,
            ),
        ],
    ]
    t_meta = Table(meta_data, colWidths=[265, 258])
    t_meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(BG_CARD)),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor(ACCENT)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 6))

    # 1. Core Idea & Problem Statement
    story.append(Paragraph("1. Core Idea &amp; Problem Statement", sec_heading))
    story.append(Paragraph(
        "Modern software engineering teams frequently struggle with inconsistent local operating system setups, "
        "dependency conflicts, and the heavy hardware footprint of local virtualization tools such as Docker Desktop "
        "or VirtualBox (which typically consume 8–16 GB of RAM). Conversely, conventional cloud virtual machines incur "
        "continuous server costs and introduce noticeable typing latency.",
        body_style,
    ))
    story.append(Paragraph(
        "<b>EnvOS</b> addresses these limitations by providing an instant-on, browser-native <b>Cloud Operating System with "
        "a Collaborative Virtual Workspace</b>. Its core idea is to deliver a complete, familiar desktop environment inside "
        "any standard web browser—combining a window manager, a multi-tab Code Studio IDE, in-browser WebAssembly code "
        "execution, an integrated virtual web browser, and team collaboration tools—without requiring any local SDKs or "
        "installations.",
        body_style,
    ))

    # 2. Review Context & End-to-End Platform Flow
    story.append(Paragraph("2. Stage 2 Review 1 Context &amp; Implemented Platform Flow", sec_heading))
    story.append(Paragraph(
        "Last semester's <b>Project Stage 1 Review</b> established the problem formulation, system architecture, and initial "
        "interface prototypes. For this semester's <b>Project Stage 2 — First Review</b>, we have integrated the end-to-end "
        "user journey and core client-side workspace applications. A user interacts with the platform through the following "
        "implemented flow:",
        body_style,
    ))

    flow_steps = [
        "<b>Step 1 — Landing Portal &amp; Onboarding:</b> Users explore the platform architecture on the landing page and navigate to login or registration.",
        "<b>Step 2 — Authentication &amp; Verification:</b> Users sign up with email/password (validated against disposable domains and verified via Resend) or sign in with Google OAuth.",
        "<b>Step 3 — Workspace Dashboard:</b> Authenticated hosts create named workspaces, generate unique 8-character room codes (<code>ws_XXXXXX</code>), export archives, or launch existing rooms.",
        "<b>Step 4 — Collaborator Join &amp; Waiting Room Lobby:</b> Team members join via shareable invite links (<code>/join/[roomCode]</code>), wait in the lobby, and are admitted by the Host with assigned roles (Host, Editor, or Viewer).",
        "<b>Step 5 — Virtual Desktop OS &amp; Integrated Apps:</b> The workspace boots to a clean desktop with a Dock, Spotlight search, and Launchpad, allowing users to open the Code Studio IDE, Virtual Browser, Finder, Notes, Messages, and Settings.",
    ]
    for step in flow_steps:
        story.append(Paragraph(f"• {step}", bullet_style))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: PRESENTLY IMPLEMENTED MODULES (DETAILED)
    # =========================================================================
    story.append(Paragraph("3. Presently Implemented Modules &amp; Capabilities", sec_heading))
    story.append(Paragraph(
        "At this first Stage 2 review milestone, the following six functional modules are implemented and operational in the codebase:",
        body_style,
    ))

    story.append(Paragraph("3.1 Authentication, Verification &amp; OAuth Security", subsec_heading))
    story.append(Paragraph(
        "Implemented in <code>auth-card.tsx</code> and <code>/api/auth/*</code> routes, supporting email/password registration, "
        "disposable/burner email filtering (<code>email-validator.ts</code>), automated verification emails via Resend, and "
        "Google OAuth with iframe-breakout handling so sign-in succeeds even inside embedded browser previews.",
        body_style,
    ))

    story.append(Paragraph("3.2 Workspace Dashboard &amp; Strict Room Isolation", subsec_heading))
    story.append(Paragraph(
        "Implemented in <code>dashboard.tsx</code> and <code>/workspace/[roomCode]/page.tsx</code>. Each workspace is strictly "
        "segregated by its unique room code across both synchronous <code>localStorage</code> (<code>envos_files_${roomCode}</code>) "
        "and Supabase PostgreSQL (<code>workspace_files</code>). New rooms start completely clean with zero leaked files from "
        "previous workspaces.",
        body_style,
    ))

    story.append(Paragraph("3.3 Waiting Room Lobby &amp; Role-Based Access UI", subsec_heading))
    story.append(Paragraph(
        "Implemented across <code>lobby-room.tsx</code>, <code>collaborator-waiting.tsx</code>, <code>ActiveRosterPopover</code>, "
        "and <code>RoleMatrixModal</code>. Hosts review incoming join requests, admit collaborators, and assign 3-tier permissions "
        "(<b>Host</b>, <b>Editor</b>, and <b>Viewer</b>).",
        body_style,
    ))

    story.append(Paragraph("3.4 Virtual Desktop OS Shell", subsec_heading))
    story.append(Paragraph(
        "Built with custom <code>MacWindow</code> and <code>MacDock</code> components. Workspaces launch to a clean desktop "
        "(zero forced pop-up windows); users explicitly open apps via the animated Dock, Launchpad, or Spotlight shortcut "
        "(<code>Ctrl+K</code> / <code>⌘Space</code>). Windows support smooth dragging, resizing, and z-index focus layering.",
        body_style,
    ))

    story.append(Paragraph("3.5 EnvOS Code Studio IDE &amp; In-Browser Execution", subsec_heading))
    story.append(Paragraph(
        "Implemented in <code>workspace-ide.tsx</code> and <code>python-runner.ts</code>. Features a multi-tab code editor, "
        "file explorer with triple-mode inline renaming (double-click, pencil button, F2), gutter-synced scrolling, GitHub public "
        "repository cloning (<code>/api/git/clone</code>), and an integrated terminal running Python 3.11 directly in-browser "
        "via Pyodide WebAssembly alongside JavaScript/Node execution and a configurable remote Runner WebSocket hook.",
        body_style,
    ))

    story.append(Paragraph("3.6 Hybrid Virtual Browser &amp; Collaboration Apps", subsec_heading))
    story.append(Paragraph(
        "<code>LightweightBrowser</code> provides multi-tab browsing with instant in-memory <code>Blob</code> URL previews for "
        "HTML/CSS/JS apps plus a local Chromium DevTools Protocol (CDP) WebSocket daemon (<code>browser-stream-daemon.mjs</code>). "
        "Integrated Finder, Collaborative Notes, Team Messages, and Settings complete the desktop suite.",
        body_style,
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: TECH STACK & PURPOSE IN IMPLEMENTATION + STAGE 2 ROADMAP
    # =========================================================================
    story.append(Paragraph("4. Technology Stack &amp; Purpose in Implementation", sec_heading))
    story.append(Paragraph(
        "Every technology in EnvOS was chosen to maximize browser responsiveness, minimize server overhead, and support "
        "scalable multi-user collaboration:",
        body_style,
    ))

    tech_data = [
        [
            Paragraph("Technology", table_cell_header),
            Paragraph("Purpose &amp; Role in EnvOS Implementation", table_cell_header),
        ],
        [
            Paragraph("<b>Next.js 16.3.6</b><br/>(App Router &amp; API)", table_cell_bold),
            Paragraph("Serves as the full-stack framework handling page routing (<code>/login</code>, <code>/dashboard</code>, <code>/join/[roomCode]</code>, <code>/workspace/[roomCode]</code>) and backend REST endpoints (<code>/api/auth/*</code>, <code>/api/git/clone</code>, <code>/api/browser/*</code>).", table_cell),
        ],
        [
            Paragraph("<b>React 19.2.8 &amp;<br/>TypeScript 5</b>", table_cell_bold),
            Paragraph("Manages complex interactive OS state—open windows, IDE tabs, terminal logs, and collaborator rosters—while enforcing strict compile-time type safety across room and file schemas.", table_cell),
        ],
        [
            Paragraph("<b>Tailwind CSS v4</b><br/>(clsx, tailwind-merge)", table_cell_bold),
            Paragraph("Provides utility-first styling for the macOS-inspired desktop shell, glassmorphic Dock, dark-mode Code Studio IDE, and responsive dashboard layouts.", table_cell),
        ],
        [
            Paragraph("<b>Framer Motion 13.4<br/>&amp; Lenis 1.3</b>", table_cell_bold),
            Paragraph("Powers fluid window mount/minimize transitions, Dock icon hover magnification, and smooth inertia scrolling on the landing portal.", table_cell),
        ],
        [
            Paragraph("<b>Lucide, Phosphor &amp;<br/>Shaders-React</b>", table_cell_bold),
            Paragraph("Supplies crisp vector icons for OS apps, file types, and IDE actions, plus GPU-accelerated shader backgrounds on the hero section.", table_cell),
        ],
        [
            Paragraph("<b>Supabase 2.119.0</b><br/>(Auth &amp; PostgreSQL)", table_cell_bold),
            Paragraph("Provides user authentication (Email/Password + Google OAuth) and cloud PostgreSQL persistence for workspace metadata (<code>workspaces</code>) and room-isolated files (<code>workspace_files</code>).", table_cell),
        ],
        [
            Paragraph("<b>Resend 6.37.0</b>", table_cell_bold),
            Paragraph("Handles reliable transactional email delivery for account verification tokens during user registration.", table_cell),
        ],
        [
            Paragraph("<b>Pyodide WebAssembly</b><br/>(Python 3.11)", table_cell_bold),
            Paragraph("Executes Python code directly inside the client's browser sandbox with zero server compute cost, streaming stdout and errors straight to the IDE terminal.", table_cell),
        ],
        [
            Paragraph("<b>WebSockets (ws 8.22)<br/>&amp; Chromium CDP</b>", table_cell_bold),
            Paragraph("Enables low-latency bidirectional streaming for the local Chromium virtual browser daemon (<code>ws://localhost:9224</code>) and the remote Runner PTY terminal bridge.", table_cell),
        ],
        [
            Paragraph("<b>Browser Web APIs</b><br/>(LocalStorage, Blob,<br/>BroadcastChannel)", table_cell_bold),
            Paragraph("<code>localStorage</code> delivers sub-5ms file hydration on reload; <code>Blob</code> URLs compile live HTML/CSS/JS previews without open ports; <code>BroadcastChannel</code> syncs same-browser room events.", table_cell),
        ],
    ]
    t_tech = Table(tech_data, colWidths=[122, 401])
    t_tech.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(BG_CARD)]),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t_tech)
    story.append(Spacer(1, 6))

    # 5. Roadmap for Upcoming Stage 2 Reviews
    story.append(Paragraph("5. Next Milestones for Stage 2 Completion", sec_heading))
    story.append(Paragraph(
        "• <b>Cross-Network Live Collaboration:</b> Upgrade same-browser <code>BroadcastChannel</code> syncing to cross-device WebSocket/CRDT multi-cursor editing so remote collaborators see live keystrokes simultaneously.<br/>"
        "• <b>Cloud Container Runner Deployment:</b> Host the remote PTY execution node inside isolated Docker/MicroVM containers for full-stack compilation (C/C++, Go, backend servers).<br/>"
        "• <b>Server-Side RBAC &amp; Bidirectional Git:</b> Enforce Host/Editor/Viewer rules via Supabase Row-Level Security, add authenticated Git push, and perform multi-user stress testing.",
        body_style,
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {output_filename}")


if __name__ == "__main__":
    out_path = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\Cloud_Operating_System_Stage2_Review1_Report.pdf"
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
    build_pdf(out_path)
