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
        self.drawRightString(margin_x + content_width, page_height - 19, "Project Stage 2 Report | Batch no. 2")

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
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True,
    )

    subsec_heading = ParagraphStyle(
        "SubSectionHeading",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=12.2,
        leading=15.0,
        textColor=colors.HexColor(ACCENT),
        spaceBefore=4,
        spaceAfter=2,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=12.0,
        leading=15.5,
        textColor=colors.HexColor(TEXT_MAIN),
        spaceAfter=4,
    )

    bullet_style = ParagraphStyle(
        "BulletDark",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=11.8,
        leading=15.2,
        textColor=colors.HexColor(TEXT_MAIN),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5,
    )

    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=11.0,
        leading=13.8,
        textColor=colors.HexColor(TEXT_MAIN),
    )

    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=11.0,
        leading=13.8,
        textColor=colors.HexColor(PRIMARY),
    )

    table_cell_header = ParagraphStyle(
        "TableCellHeader",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=11.3,
        leading=14.2,
        textColor=colors.white,
    )

    story = []

    # =========================================================================
    # PAGE 1: TITLE, METADATA, PLATFORM FLOW OVERVIEW & STATUS MATRIX
    # =========================================================================
    story.append(Paragraph("Cloud Operating System with Collaborative Virtual Workspace", title_style))
    story.append(Paragraph("Project Stage 2 Status Report | Batch no. 2", subtitle_style))

    # Unified Metadata Table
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
    story.append(Spacer(1, 7))

    # 1. Project Status & Implemented Platform Flow
    story.append(Paragraph("1. Project Status &amp; Implemented Platform Flow", sec_heading))
    story.append(Paragraph(
        "The <b>EnvOS</b> platform has completed its core frontend, authentication, workspace joining, and integrated "
        "in-browser workspace applications. Users currently progress through an end-to-end flow: <b>Landing Portal</b> "
        "→ <b>Authentication</b> (Email/Resend verification &amp; Google OAuth) → <b>Dashboard</b> (create/launch/export rooms) "
        "→ <b>Join &amp; Waiting Room Lobby</b> (<code>/join/[roomCode]</code> with Host admission &amp; role assignment) "
        "→ <b>Virtual Desktop OS</b> (<code>/workspace/[roomCode]</code> with clean desktop boot, Dock, Spotlight, and movable windows).",
        body_style,
    ))
    story.append(Paragraph(
        "Inside the workspace, the <b>Code Studio IDE</b> (multi-tab editor, file tree, inline rename, GitHub public repo cloner, "
        "in-browser Pyodide Python/Node terminal), <b>Lightweight Browser</b> (Blob live preview + local Chromium CDP stream), "
        "<b>Finder</b>, <b>Notes</b>, and <b>Messages</b> are integrated with room-isolated storage. <b>Project Stage 2</b> now focuses "
        "on upgrading local/prototype collaboration and runner bridges into full cross-network real-time sync and cloud execution.",
        body_style,
    ))
    story.append(Spacer(1, 3))

    # 2. Module-Wise Status Matrix
    story.append(Paragraph("2. Module-Wise Implementation Status Matrix", sec_heading))

    status_data = [
        [
            Paragraph("Platform Module", table_cell_header),
            Paragraph("Current Status", table_cell_header),
            Paragraph("Implemented Scope vs. Remaining Stage 2 Work", table_cell_header),
        ],
        [
            Paragraph("<b>Authentication &amp; Verify</b>", table_cell_bold),
            Paragraph("<font color='#15803D'><b>Completed</b></font>", table_cell),
            Paragraph("Email/password login &amp; registration, disposable-email blocker, Resend verification, and iframe-safe Google OAuth.", table_cell),
        ],
        [
            Paragraph("<b>Dashboard &amp; Room Join</b>", table_cell_bold),
            Paragraph("<font color='#15803D'><b>Completed</b></font>", table_cell),
            Paragraph("Room code generation (<code>ws_XXXXXX</code>), invite links, Waiting Room Lobby, Host admission, and Role Matrix UI.", table_cell),
        ],
        [
            Paragraph("<b>Desktop OS Shell &amp; Apps</b>", table_cell_bold),
            Paragraph("<font color='#15803D'><b>Completed</b></font>", table_cell),
            Paragraph("Clean desktop launch, Dock, Launchpad, Spotlight, <code>MacWindow</code>, Finder, Notes, Messages, and Settings UI.", table_cell),
        ],
        [
            Paragraph("<b>Code Studio IDE &amp; Wasm</b>", table_cell_bold),
            Paragraph("<font color='#15803D'><b>Completed</b></font>", table_cell),
            Paragraph("Multi-tab editor, triple-mode rename, GitHub public clone, Pyodide Python 3.11/Node runner, and room-isolated storage.", table_cell),
        ],
        [
            Paragraph("<b>Virtual Web Browser</b>", table_cell_bold),
            Paragraph("<font color='#0284C7'><b>Integrated (Local)</b></font>", table_cell),
            Paragraph("Blob URL live preview &amp; local Chromium CDP WebSocket daemon; remote cloud browser hosting pending for Stage 2.", table_cell),
        ],
        [
            Paragraph("<b>Cross-Network Live Sync</b>", table_cell_bold),
            Paragraph("<font color='#B45309'><b>Pending (Stage 2)</b></font>", table_cell),
            Paragraph("Upgrade same-browser <code>BroadcastChannel</code> sync to real-time cross-device WebSocket/CRDT multi-cursor code editing.", table_cell),
        ],
        [
            Paragraph("<b>Cloud Runner &amp; RBAC</b>", table_cell_bold),
            Paragraph("<font color='#B45309'><b>Pending (Stage 2)</b></font>", table_cell),
            Paragraph("Deploy containerized remote PTY runner (Docker/MicroVMs), bidirectional Git push, and server-side RBAC enforcement.", table_cell),
        ],
    ]
    t_status = Table(status_data, colWidths=[116, 88, 319])
    t_status.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(PRIMARY)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_LIGHT)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(BG_CARD)]),
        ("TOPPADDING", (0, 0), (-1, -1), 3.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t_status)

    # Force Page Break to Page 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: IMPLEMENTED FLOW DETAILS, REMAINING STAGE 2 WORK & CONCLUSION
    # =========================================================================
    story.append(Paragraph("3. Detailed Breakdown of Currently Implemented Flow", sec_heading))
    story.append(Paragraph(
        "The following end-to-end capabilities are verified and operational in the current codebase:",
        body_style,
    ))

    completed_items = [
        "<b>Authentication &amp; User Onboarding:</b> Implemented in <code>auth-card.tsx</code> and <code>/api/auth/*</code> with Supabase Auth, disposable-email filtering, Resend verification emails, and Google OAuth with top-level window fallback.",
        "<b>Workspace Creation, Joining &amp; Lobby Governance:</b> Implemented across <code>dashboard.tsx</code>, <code>/join/[roomCode]</code>, <code>lobby-room.tsx</code>, and <code>collaborator-waiting.tsx</code>, enabling room creation, invite links, and Host-controlled admission with Host/Editor/Viewer roles.",
        "<b>Desktop OS &amp; Integrated Applications:</b> Built in <code>/workspace/[roomCode]/page.tsx</code> with clean desktop boot (zero auto-opened windows), Dock launching, Spotlight search, Finder, Settings, Notes, and Team Messages.",
        "<b>EnvOS Code Studio &amp; In-Browser Runtime:</b> Integrated <code>workspace-ide.tsx</code> with multi-tab editing, inline file renaming, GitHub repo cloning (<code>/api/git/clone</code>), Pyodide Python 3.11 Wasm execution (<code>python-runner.ts</code>), and strict per-room file isolation (<code>envos_files_${roomCode}</code> + Supabase <code>workspace_files</code>).",
        "<b>Hybrid Virtual Browser:</b> Integrated <code>lightweight-browser.tsx</code> supporting instant HTML/CSS/JS Blob previews alongside a local Chromium CDP screencast bridge (<code>browser-stream-daemon.mjs</code>).",
    ]
    for item in completed_items:
        story.append(Paragraph(f"• {item}", bullet_style))

    story.append(Spacer(1, 5))

    # 4. Remaining Work to be Completed in Project Stage 2
    story.append(Paragraph("4. Remaining Work to Be Completed in Project Stage 2", sec_heading))
    story.append(Paragraph(
        "To transition from the current single-host/local-bridge implementation to a fully distributed multi-user cloud platform, "
        "the following components remain to be built and verified in <b>Project Stage 2</b>:",
        body_style,
    ))

    pending_items = [
        "<b>Cross-Network Real-Time Code &amp; Cursor Sync:</b> Replace local-tab <code>BroadcastChannel</code> syncing (<code>room-sync.ts</code>) with Supabase Realtime / WebSocket CRDT synchronization so remote collaborators on different devices see live code edits and cursors simultaneously.",
        "<b>Production Cloud Container Runner:</b> Deploy the remote PTY execution backend (currently a configurable <code>localhost:5000</code> client hook) onto isolated Docker/MicroVM containers for multi-language compilation and persistent cloud terminals.",
        "<b>Server-Side RBAC &amp; Security Enforcement:</b> Enforce Host, Editor, and Viewer permissions across all Supabase Row-Level Security (RLS) policies and API routes rather than client-side UI checks alone.",
        "<b>Bidirectional Git Workflows &amp; Final Testing:</b> Add authenticated Git commit/push support, remote cloud browser streaming, and end-to-end multi-user load testing.",
    ]
    for item in pending_items:
        story.append(Paragraph(f"• {item}", bullet_style))

    story.append(Spacer(1, 6))

    # 5. Conclusion
    story.append(Paragraph("5. Conclusion", sec_heading))
    story.append(Paragraph(
        "The <b>EnvOS</b> platform currently features a complete <b>UI</b>, <b>Authentication</b>, <b>Workspace Joining/Lobby</b>, "
        "<b>Desktop OS Shell</b>, and an integrated <b>Code Studio IDE</b> with client-side WebAssembly execution and room-isolated "
        "storage. In <b>Project Stage 2</b>, the team will complete cross-network real-time collaborative editing, containerized "
        "cloud execution, server-side RBAC enforcement, and final multi-user testing to deliver the complete cloud operating system.",
        body_style,
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {output_filename}")


if __name__ == "__main__":
    out_path = r"r:\EnvOS\Pdf and diagrams\pdfs,diagrams\Cloud_Operating_System_Stage2_Report.pdf"
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
    build_pdf(out_path)
