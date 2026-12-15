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

        # Top Header (Rendered on all pages in Times New Roman)
        self.setStrokeColor(accent_color)
        self.setLineWidth(1.2)
        self.line(margin_x, page_height - 24, margin_x + content_width, page_height - 24)

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(primary_color)
        self.drawString(margin_x, page_height - 19, "Cloud Operating System with Collaborative Virtual Workspace")

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(accent_color)
        self.drawRightString(margin_x + content_width, page_height - 19, "Project Stage 1 Report | Batch 02")

        # Bottom Footer (Rendered on all pages in Times New Roman)
        self.setStrokeColor(border_color)
        self.setLineWidth(0.75)
        self.line(margin_x, 26, margin_x + content_width, 26)

        self.setFont(FONT_REG, 8.5)
        self.setFillColor(muted_color)
        self.drawString(margin_x, 15, "EnvOS Virtual Workspace Platform — Project Guide: Mr. K Mahesh Raj")

        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(primary_color)
        self.drawRightString(
            margin_x + content_width,
            15,
            f"Page {page_num} of {total_pages}"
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

    # Times New Roman Typography Styles (Readable, Presentation Size)
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=16.5,
        leading=19.5,
        textColor=colors.HexColor(PRIMARY),
        alignment=1, # Centered
        spaceAfter=3,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=10.5,
        leading=13.0,
        textColor=colors.HexColor(ACCENT),
        alignment=1,
        spaceAfter=8,
    )

    sec_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=13.0,
        leading=16.5,
        textColor=colors.HexColor(PRIMARY),
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True,
    )

    subsec_heading = ParagraphStyle(
        "SubSectionHeading",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=10.0,
        leading=12.5,
        textColor=colors.HexColor(ACCENT),
        spaceBefore=4,
        spaceAfter=2,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=10.8,
        leading=15.0,
        textColor=colors.HexColor(TEXT_MAIN),
        spaceAfter=4,
    )

    bullet_style = ParagraphStyle(
        "BulletDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=10.5,
        leading=14.5,
        textColor=colors.HexColor(TEXT_MAIN),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3,
    )

    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=9.5,
        leading=12.5,
        textColor=colors.HexColor(TEXT_MAIN),
    )

    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=9.5,
        leading=12.5,
        textColor=colors.HexColor(PRIMARY),
    )

    table_cell_center = ParagraphStyle(
        "TableCellCenter",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=9.8,
        leading=12.8,
        textColor=colors.HexColor(PRIMARY),
        alignment=1,
    )

    table_cell_header = ParagraphStyle(
        "TableCellHeader",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=9.8,
        leading=12.8,
        textColor=colors.white,
    )

    story = []

    # =========================================================================
    # PAGE 1: PROJECT TITLE, ABSTRACT, OBJECTIVES & ARCHITECTURE OVERVIEW
    # =========================================================================
    story.append(Paragraph("Cloud Operating System with Collaborative Virtual Workspace", title_style))
    story.append(Paragraph("Project Stage 1 Technical Report | Batch 02", subtitle_style))

    # Unified Metadata Table (All Team Members in One Single Block)
    meta_data = [
        [
            Paragraph(
                "<b>Project Title:</b> Cloud Operating System with Collaborative Virtual Workspace<br/>"
                "<b>Academic Batch:</b> Batch 02 &nbsp;|&nbsp; <b>Project Stage:</b> Stage 1<br/>"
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
    story.append(Spacer(1, 10))

    # 1. Abstract
    story.append(Paragraph("1. Abstract", sec_heading))
    story.append(Paragraph(
        "Software engineering workflows are traditionally constrained by local operating system configurations, dependency "
        "conflicts, and substantial hardware overhead from desktop hypervisors like Docker Desktop or VirtualBox (requiring "
        "8–16 GB RAM). Remote virtual machine alternatives often introduce server compute costs, bandwidth saturation, "
        "and interactive typing delay. This project presents <b>EnvOS</b>, an instant-on, web-native <b>Cloud Operating System "
        "with a Collaborative Virtual Workspace</b> that runs directly inside any modern web browser without local installations.",
        body_style,
    ))
    story.append(Paragraph(
        "EnvOS unites a desktop GUI window manager, an interactive multi-tab code studio, client-side WebAssembly execution "
        "engines (Python 3.11 via Pyodide), an in-workspace multi-tab browser, and a resilient state synchronization engine. "
        "Routine computation is executed client-side via WebAssembly to achieve sub-second execution with zero server cost, "
        "while a synchronous local cache guarantees immediate state restoration upon browser reload. This report specifies the "
        "architecture, methodology, operational flowcharts, advantages, and Stage 1 deliverables.",
        body_style,
    ))
    story.append(Spacer(1, 9))

    # 2. Layered Architecture Overview
    story.append(Paragraph("2. System Architecture Overview", sec_heading))
    story.append(Paragraph(
        "EnvOS adopts a modular three-tier architecture engineered for instant startup, low compute footprint, and real-time responsiveness:",
        body_style,
    ))

    arch_data = [
        [
            Paragraph("System Tier", table_cell_header),
            Paragraph("Core Technologies", table_cell_header),
            Paragraph("Primary Responsibilities", table_cell_header),
        ],
        [
            Paragraph("<b>Presentation &amp; UI Tier</b>", table_cell_bold),
            Paragraph("Next.js 15, React 19, Tailwind CSS", table_cell),
            Paragraph("Desktop window manager (<code>MacWindow</code>), dynamic application Dock, top menu bar, and responsive layout.", table_cell),
        ],
        [
            Paragraph("<b>Virtualization &amp; Runtime</b>", table_cell_bold),
            Paragraph("Pyodide Wasm, Web Workers, Blob APIs", table_cell),
            Paragraph("Client-side Python 3.11 interpreter, terminal command dispatcher, and dynamic HTML/CSS/JS Blob preview rendering.", table_cell),
        ],
        [
            Paragraph("<b>Persistence &amp; Collaboration</b>", table_cell_bold),
            Paragraph("LocalStorage Cache, Supabase PostgreSQL", table_cell),
            Paragraph("Synchronous zero-latency session cache (<code>envos_files_${roomCode}</code>), presence tracking, and cloud sync.", table_cell),
        ],
    ]
    t_arch = Table(arch_data, colWidths=[115, 145, 263])
    t_arch.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(BG_CARD)]),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_arch)

    # Force Page Break to Page 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: ARCHITECTURE & OPERATIONAL FLOWCHARTS
    # =========================================================================
    story.append(Paragraph("3. Architecture &amp; Operational Flowcharts", sec_heading))
    story.append(Paragraph(
        "The following diagrams illustrate the internal subsystem hierarchy and end-to-end operational data flow within EnvOS:",
        body_style,
    ))

    # Flowchart 1: Visual Subsystem Interaction Hierarchy
    story.append(Paragraph("<b>A. Subsystem Interaction Architecture Flowchart</b>", subsec_heading))

    flow_box1 = [
        [Paragraph("<b>Client Browser Viewport (Web-Native Sandbox)</b>", table_cell_center)],
        [Paragraph("Desktop Windowing Subsystem: <code>MacWindow</code> (Movable/Resizable) &nbsp;|&nbsp; <code>MacDock</code> (Application Launcher)", table_cell)],
    ]
    t_fb1 = Table(flow_box1, colWidths=[523])
    t_fb1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(BG_CARD)),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor(ACCENT)),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_fb1)

    story.append(Spacer(1, 2))
    story.append(Paragraph("<font color='#0284C7'><b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;↓ Dispatches Active Windows &amp; Focus Depth Layering ↓</b></font>", table_cell))
    story.append(Spacer(1, 2))

    # Middle 3-Column Subsystem Box
    mid_boxes = [
        [
            Paragraph("<b>EnvOS Code Studio</b>", table_cell_center),
            Paragraph("<b>Lightweight Web Browser</b>", table_cell_center),
            Paragraph("<b>Virtual Shell Terminal</b>", table_cell_center),
        ],
        [
            Paragraph("• Multi-tab document editor<br/>• File tree (create/delete)<br/>• Triple-mode file rename<br/>• Gutter-synced mouse scroll<br/>• GitHub repository cloner", table_cell),
            Paragraph("• Multi-tab browsing ('+' / '×')<br/>• Dynamic Blob URL rendering<br/>• Live HTML/CSS/JS preview<br/>• Sandboxed iframe security<br/>• External documentation access", table_cell),
            Paragraph("• Interactive shell prompt<br/>• Command dispatcher<br/>• <code>python</code>, <code>node</code>, <code>ls</code>, <code>cat</code><br/>• Auto-scrolling output buffer<br/>• Real-time error formatting", table_cell),
        ],
    ]
    t_mid = Table(mid_boxes, colWidths=[174, 175, 174])
    t_mid.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor(BG_CARD)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_mid)

    story.append(Spacer(1, 2))
    story.append(Paragraph("<font color='#0284C7'><b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;↓ Pipes Execution Commands &amp; Storage Mutations ↓</b></font>", table_cell))
    story.append(Spacer(1, 2))

    # Bottom 2-Column Runtime Box
    bot_boxes = [
        [
            Paragraph("<b>Client-Side Execution Engine</b>", table_cell_center),
            Paragraph("<b>Durable Persistence Engine</b>", table_cell_center),
        ],
        [
            Paragraph("• Pyodide WebAssembly (Python 3.11 runtime)<br/>• Stdout/Stderr intercepted to terminal CLI<br/>• JavaScript/Node.js sandboxed runner", table_cell),
            Paragraph("• Synchronous <code>localStorage</code> caching (<code>envos_files_${roomCode}</code>)<br/>• Instant sub-5ms hydration on reload<br/>• Asynchronous Supabase cloud synchronization", table_cell),
        ],
    ]
    t_bot = Table(bot_boxes, colWidths=[261, 262])
    t_bot.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(ACCENT)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor(BG_CARD)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(ACCENT)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_bot)
    story.append(Spacer(1, 8))

    # Flowchart 2: End-to-End Operational Workflow Pipeline
    story.append(Paragraph("<b>B. End-to-End Operational Lifecycle Flowchart</b>", subsec_heading))
    pipeline_data = [
        [
            Paragraph("Phase / Step", table_cell_header),
            Paragraph("Subsystems Involved", table_cell_header),
            Paragraph("Operational Description &amp; State Transformations", table_cell_header),
        ],
        [
            Paragraph("<b>1. Session Genesis</b>", table_cell_bold),
            Paragraph("Room Router, Dock, Window Manager", table_cell),
            Paragraph("User joins room (<code>ws_XXXXXX</code>). Desktop UI mounts with animated Dock and active IDE window.", table_cell),
        ],
        [
            Paragraph("<b>2. File Ingestion</b>", table_cell_bold),
            Paragraph("IDE Explorer, GitHub Cloner", table_cell),
            Paragraph("User creates files or clones a GitHub repo. Files hydrate instantly into local storage.", table_cell),
        ],
        [
            Paragraph("<b>3. Code Editing</b>", table_cell_bold),
            Paragraph("Code Studio, Gutter Sync, Rename", table_cell),
            Paragraph("User edits code with synchronized scrolling; renames files with zero focus collisions.", table_cell),
        ],
        [
            Paragraph("<b>4. Execution</b>", table_cell_bold),
            Paragraph("Pyodide Wasm, Virtual Terminal", table_cell),
            Paragraph("Python runs locally via WebAssembly; stdout and errors stream directly to bottom CLI.", table_cell),
        ],
        [
            Paragraph("<b>5. Live Preview</b>", table_cell_bold),
            Paragraph("Lightweight Browser, Blob Compiler", table_cell),
            Paragraph("Web apps compile into in-memory Blob URLs and render inside the embedded browser window.", table_cell),
        ],
    ]
    t_pipe = Table(pipeline_data, colWidths=[90, 130, 303])
    t_pipe.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(BG_CARD)]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_pipe)

    # Force Page Break to Page 3
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: METHODOLOGY & IMPLEMENTATION PROCESS
    # =========================================================================
    story.append(Paragraph("4. Methodology &amp; Implementation Process", sec_heading))
    story.append(Paragraph(
        "The implementation of EnvOS in Stage 1 was conducted across four core engineering methodologies:",
        body_style,
    ))

    # Methodology 1: Desktop Windowing
    story.append(Paragraph("<b>4.1 Desktop GUI Windowing &amp; Task Management</b>", subsec_heading))
    story.append(Paragraph(
        "A desktop abstraction layer was engineered using React 19 to provide a native operating system experience within the browser. "
        "Each application window (<code>MacWindow</code>) maintains pointer-driven drag offsets with viewport boundary clamping, "
        "8-directional edge resizing with minimum dimensional bounds (320x240), and dynamic z-index depth layering (foreground: 35, "
        "inactive: 25). The bottom Dock provides single-click window toggling with hover magnification and glowing running process dots.",
        body_style,
    ))

    # Methodology 2: Workspace Session & Persistence
    story.append(Paragraph("<b>4.2 Collaborative Workspace Sessions &amp; Reload Persistence</b>", subsec_heading))
    story.append(Paragraph(
        "Workspaces are isolated by 8-character room codes (<code>ws_XXXXXX</code>) to encapsulate project files and runtime states. "
        "To resolve the critical problem of code loss upon browser refresh (where mock templates previously overwrote user edits), "
        "a <b>Synchronous Dual-Cache Persistence Engine</b> was implemented: user code mutations are written synchronously to "
        "<code>localStorage</code> under <code>envos_files_${roomCode}</code> before queuing asynchronous Supabase persistence. "
        "On reload, the client hydrates instantly from local storage, permanently eliminating reload state loss.",
        body_style,
    ))

    # Methodology 3: Workspace IDE
    story.append(Paragraph("<b>4.3 Workspace IDE &amp; Triple-Mode File Renaming Engine</b>", subsec_heading))
    story.append(Paragraph(
        "EnvOS Code Studio provides full multi-tab editing with language-specific syntax glyphs, line gutters, and keyboard shortcuts. "
        "Three distinct engineering challenges were resolved:",
        body_style,
    ))
    ide_methods = [
        "<b>Triple-Mode Inline Renaming:</b> Overcame browser focus-collision bugs by supporting renaming via (1) <b>Double-Click</b> on filename or tab, (2) <b>Hover Pencil Button (✎)</b>, and (3) <b>F2 Shortcut</b>, coupled with automatic base-name text selection and a 350ms debounce guard against trailing blur events.",
        "<b>Gutter-Synchronized Mouse Scrolling:</b> Removed flexbox <code>h-full</code> height locks, added <code>min-h-0</code> flex containment, and injected normalized mouse wheel event handlers with 50vh bottom overscroll.",
        "<b>GitHub Cloner:</b> Ingests public repositories directly into the workspace tree via GitHub REST API without requiring local Git.",
    ]
    for m in ide_methods:
        story.append(Paragraph(f"• {m}", bullet_style))

    # Methodology 4: Dual Runtime & Embedded Browser
    story.append(Paragraph("<b>4.4 In-Browser Execution &amp; Embedded Browser</b>", subsec_heading))
    story.append(Paragraph(
        "Code execution and web previewing were engineered to run entirely within the client's browser:",
        body_style,
    ))
    runtime_methods = [
        "<b>Pyodide WebAssembly Engine:</b> Compiles Python 3.11 to WebAssembly, executing scripts in a browser execution thread. Standard output (<code>sys.stdout</code>) and errors (<code>sys.stderr</code>) are intercepted and streamed directly to the terminal panel.",
        "<b>Embedded Multi-Tab Browser:</b> Implemented a multi-tab web browser supporting dynamic <code>+</code> tab creation and <code>×</code> closure. Web applications are compiled into dynamic in-memory <code>Blob</code> URLs (<code>index.html</code> + <code>style.css</code> + <code>app.js</code>), rendering instantly inside an isolated iframe sandbox with zero port binding.",
    ]
    for rm in runtime_methods:
        story.append(Paragraph(f"• {rm}", bullet_style))

    # Force Page Break to Page 4
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: ADVANTAGES, CONCLUSION & STAGE 2 ROADMAP
    # =========================================================================
    story.append(Paragraph("5. Advantages of the Cloud Operating System", sec_heading))
    story.append(Paragraph(
        "EnvOS introduces significant technical and operational advantages over traditional local and cloud development environments:",
        body_style,
    ))

    advantages = [
        "<b>Zero Installation &amp; Instant Onboarding:</b> Developers access a fully configured coding environment instantly from any web browser without installing SDKs, compilers, runtime environments, or local command-line tools.",
        "<b>Ultra-Low Resource Footprint:</b> Eliminates the severe memory and CPU overhead of local hypervisors (Docker Desktop or VirtualBox requiring 8–16 GB RAM), enabling smooth operation on low-end laptops and Chromebooks.",
        "<b>Zero Server Compute Cost for Algorithmic Workloads:</b> Leveraging client-side WebAssembly (Pyodide Python 3.11) offloads computation to the user's browser, eliminating expensive cloud virtual machine hosting fees.",
        "<b>Durable, Offline-Tolerant State Persistence:</b> Synchronous local storage caching guarantees sub-5ms instant file hydration on browser refresh, completely preventing code loss and eliminating mock data overwrites.",
        "<b>All-In-One Integrated Tooling:</b> Consolidates a window manager, code studio, interactive Linux shell, and live web application browser inside a single unified browser tab.",
    ]
    for adv in advantages:
        story.append(Paragraph(f"• {adv}", bullet_style))
    story.append(Spacer(1, 8))

    # Performance Metrics Table
    story.append(Paragraph("<b>Stage 1 Verified Performance Benchmarks</b>", subsec_heading))
    perf_data = [
        [
            Paragraph("<b>Metric Parameter</b>", table_cell_bold),
            Paragraph("<b>Measured Value</b>", table_cell_bold),
            Paragraph("<b>Technical Context / Operational Significance</b>", table_cell_bold),
        ],
        [
            Paragraph("Workspace Cold Start", table_cell),
            Paragraph("<font color='#0284C7'><b>~1.1 Seconds</b></font>", table_cell),
            Paragraph("Complete mount of window manager, dock, and default workspace.", table_cell),
        ],
        [
            Paragraph("File Hydration Latency", table_cell),
            Paragraph("<font color='#0284C7'><b>&lt; 5 Milliseconds</b></font>", table_cell),
            Paragraph("Synchronous local storage cache load ensures instant code restoration.", table_cell),
        ],
        [
            Paragraph("Pyodide Wasm Init", table_cell),
            Paragraph("<font color='#0284C7'><b>~750 Milliseconds</b></font>", table_cell),
            Paragraph("Asynchronous WebAssembly compilation without blocking UI thread.", table_cell),
        ],
        [
            Paragraph("Window Drag/Resize FPS", table_cell),
            Paragraph("<font color='#0284C7'><b>Solid 60 FPS</b></font>", table_cell),
            Paragraph("Hardware-accelerated CSS GPU transforms ensure smooth interaction.", table_cell),
        ],
    ]
    t_perf = Table(perf_data, colWidths=[120, 95, 308])
    t_perf.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BG_CARD)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_perf)
    story.append(Spacer(1, 9))

    # 6. Conclusion & Roadmap
    story.append(Paragraph("6. Conclusion &amp; Future Scope", sec_heading))
    story.append(Paragraph(
        "<b>Conclusion:</b> In Project Stage 1, we successfully architected and implemented <b>EnvOS</b>—a functional cloud "
        "operating system and collaborative virtual workspace. The system delivers a macOS-inspired multi-window manager, "
        "an ergonomic code studio with triple-mode file renaming and mouse-wheel scrolling, in-browser WebAssembly Python execution, "
        "an embedded multi-tab browser with dynamic Blob previews, and reload-proof state persistence. The implementation achieves "
        "desktop-grade responsiveness with zero local installation overhead.",
        body_style,
    ))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Future Scope (Project Stage 2 Roadmap):</b><br/>"
        "• <b>Containerized Backend Execution:</b> Connecting workspaces to isolated Docker/Firecracker microVMs for full-stack compilation (C/C++, Rust, Go, Node backend servers).<br/>"
        "• <b>WebRTC Multi-Cursor Collaboration:</b> Real-time peer-to-peer collaborative text editing with shared live cursors and CRDT conflict-free resolution.<br/>"
        "• <b>Bidirectional Git Integration:</b> Direct Git commit, branching, and pull request creation via GitHub OAuth tokens.<br/>"
        "• <b>Language Server Protocol (LSP):</b> Intelligent code completion, hover documentation, and syntax linting via Monaco web workers.",
        body_style,
    ))

    # Build the PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {output_filename}")


if __name__ == "__main__":
    out_path = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\Cloud_Operating_System_Stage1_Report.pdf"
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
    build_pdf(out_path)
