import pathlib
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

OUT_DOCX = pathlib.Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\Letter_of_Response_VT-2026-04032.docx"
)

REV_BLUE = RGBColor(0, 60, 180)
TEXT_BLACK = RGBColor(20, 20, 20)
COMMENT_GRAY = RGBColor(45, 45, 45)
BORDER_GRAY = "B0B8C4"
REV_HEX = "003CB4"
QUOTE_BG = "F5F8FF"


def set_run_font(run, size_pt=10.5, bold=False, italic=False, color=TEXT_BLACK, ascii_font="Times New Roman"):
    run.font.name = ascii_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:cs"), ascii_font)
    rFonts.set(qn("w:eastAsia"), "SimSun")


def _find_matching_brace(s, open_idx):
    depth = 0
    for i in range(open_idx, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError(f"Unmatched brace at {open_idx} in {s!r}")


def add_rich_runs(p, text, base_color=TEXT_BLACK, size_pt=10.5, base_italic=False, base_bold=False, sup=False, sub=False):
    i = 0
    n = len(text)
    buf = []

    def flush_buf():
        if buf:
            r = p.add_run("".join(buf))
            set_run_font(r, size_pt=size_pt, bold=base_bold, italic=base_italic, color=base_color)
            if sup:
                r.font.superscript = True
            if sub:
                r.font.subscript = True
            buf.clear()

    while i < n:
        if text[i:i + 2] == "[[":
            m_tag = re.match(r"\[\[(BU|B|I|U):", text[i:])
            if m_tag:
                end_idx = text.find("]]", i + len(m_tag.group(0)))
                if end_idx != -1:
                    flush_buf()
                    tag = m_tag.group(1)
                    inner = text[i + len(m_tag.group(0)):end_idx]
                    nb = base_bold or ("B" in tag)
                    ni = base_italic or (tag == "I")
                    nc = REV_BLUE if ("U" in tag) else base_color
                    add_rich_runs(p, inner, base_color=nc, size_pt=size_pt, base_italic=ni, base_bold=nb, sup=sup, sub=sub)
                    i = end_idx + 2
                    continue
        if i + 1 < n and text[i] in ("^", "_") and text[i + 1] == "{":
            flush_buf()
            kind = text[i]
            end_brace = _find_matching_brace(text, i + 1)
            inner = text[i + 2:end_brace]
            add_rich_runs(
                p,
                inner,
                base_color=base_color,
                size_pt=size_pt,
                base_italic=base_italic,
                base_bold=base_bold,
                sup=(True if kind == "^" else sup),
                sub=(True if kind == "_" else sub),
            )
            i = end_brace + 1
            continue
        buf.append(text[i])
        i += 1
    flush_buf()


def set_para_spacing(p, before=0, after=4, line=1.16, left_indent_cm=0.0):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if left_indent_cm:
        pf.left_indent = Cm(left_indent_cm)


def set_para_border_shade(p, left_color=None, left_sz="12", shade_fill=None, bottom_color=None, bottom_sz="6"):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    if left_color:
        left = OxmlElement("w:left")
        left.set(qn("w:val"), "single")
        left.set(qn("w:sz"), left_sz)
        left.set(qn("w:space"), "8")
        left.set(qn("w:color"), left_color)
        pBdr.append(left)
    if bottom_color:
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), bottom_sz)
        bottom.set(qn("w:space"), "4")
        bottom.set(qn("w:color"), bottom_color)
        pBdr.append(bottom)
    pPr.append(pBdr)
    if shade_fill:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{shade_fill}"/>')
        pPr.append(shd)


def set_cell_margins(cell, top=50, bottom=50, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, spec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        if spec is None:
            node.set(qn("w:val"), "nil")
        else:
            val, sz, color = spec
            node.set(qn("w:val"), val)
            node.set(qn("w:sz"), str(sz))
            node.set(qn("w:space"), "0")
            node.set(qn("w:color"), color)
        tcBorders.append(node)
    tcPr.append(tcBorders)


def set_table_widths(table, col_widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Cm(col_widths_cm[idx])


def add_section_heading(doc, title, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    set_para_spacing(p, before=6, after=6, line=1.16)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size_pt=13, bold=True, color=TEXT_BLACK)
    set_para_border_shade(p, bottom_color="202020", bottom_sz="8")
    return p


def add_divider(doc):
    p = doc.add_paragraph()
    set_para_spacing(p, before=4, after=6, line=1.0)
    set_para_border_shade(p, bottom_color=BORDER_GRAY, bottom_sz="6")
    return p


def add_prose(doc, text, before=2, after=5, color=TEXT_BLACK):
    p = doc.add_paragraph()
    set_para_spacing(p, before=before, after=after, line=1.16)
    add_rich_runs(p, text, base_color=color, size_pt=10.5)
    return p


def add_comment(doc, label, text):
    p = doc.add_paragraph()
    set_para_spacing(p, before=3, after=5, line=1.16)
    add_rich_runs(p, f"[[B:{label}]] [[I:{text}]]", base_color=COMMENT_GRAY, size_pt=10.2)
    return p


def add_quote_text(doc, text, after=3):
    p = doc.add_paragraph()
    set_para_spacing(p, before=2, after=after, line=1.14, left_indent_cm=0.55)
    set_para_border_shade(p, left_color=REV_HEX, left_sz="12", shade_fill=QUOTE_BG)
    add_rich_runs(p, text, base_color=REV_BLUE, size_pt=10.0)
    return p


def add_quote_bullet(doc, idx_str, title_str, body_str):
    p = doc.add_paragraph()
    set_para_spacing(p, before=1, after=3, line=1.14, left_indent_cm=0.85)
    set_para_border_shade(p, left_color=REV_HEX, left_sz="12", shade_fill=QUOTE_BG)
    add_rich_runs(p, f"{idx_str} [[I:{title_str}]] {body_str}", base_color=REV_BLUE, size_pt=10.0)
    return p


def add_quote_eq(doc, lines, eq_tag):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    row = tbl.rows[0]
    c_eq, c_tag = row.cells[0], row.cells[1]
    set_table_widths(tbl, [14.6, 1.8])

    set_cell_borders(c_eq, left=("single", 12, REV_HEX))
    set_cell_borders(c_tag)
    for c in (c_eq, c_tag):
        set_cell_margins(c, top=40, bottom=40, left=120, right=60)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = c._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{QUOTE_BG}"/>'))

    for idx, line in enumerate(lines):
        p = c_eq.paragraphs[0] if idx == 0 else c_eq.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=1, after=1, line=1.14)
        add_rich_runs(p, line, base_color=REV_BLUE, size_pt=10.0)

    pt = c_tag.paragraphs[0]
    pt.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_para_spacing(pt, before=0, after=0, line=1.1)
    r_tag = pt.add_run(eq_tag)
    set_run_font(r_tag, size_pt=10.0, bold=False, color=REV_BLUE)

    sp = doc.add_paragraph()
    set_para_spacing(sp, before=0, after=2, line=0.6)


def add_three_line_table(doc, caption_text, headers, rows_data, col_widths_cm, blue_cols=None):
    if blue_cols is None:
        blue_cols = set()
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next = True
    set_para_spacing(cap, before=4, after=3, line=1.12)
    add_rich_runs(cap, f"[[BU:{caption_text}]]", base_color=REV_BLUE, size_pt=10.0)

    tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(tbl, col_widths_cm)

    hdr_cells = tbl.rows[0].cells
    for j, h in enumerate(headers):
        c = hdr_cells[j]
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c, top=60, bottom=60, left=70, right=70)
        set_cell_borders(c, top=("single", 12, "000000"), bottom=("single", 6, "000000"))
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=0, line=1.1)
        add_rich_runs(p, f"[[B:{h}]]", base_color=TEXT_BLACK, size_pt=9.5)

    n_rows = len(rows_data)
    for i, rdata in enumerate(rows_data):
        row_cells = tbl.rows[i + 1].cells
        is_last = (i == n_rows - 1)
        for j, val in enumerate(rdata):
            c = row_cells[j]
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(c, top=48, bottom=48, left=70, right=70)
            b_bot = ("single", 12, "000000") if is_last else None
            b_top = ("single", 4, "888888") if (caption_text.startswith("Table VI") and i in (3, 6)) else None
            set_cell_borders(c, top=b_top, bottom=b_bot)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            set_para_spacing(p, before=0, after=0, line=1.1)
            color = REV_BLUE if j in blue_cols else TEXT_BLACK
            add_rich_runs(p, val, base_color=color, size_pt=9.5)

    sp = doc.add_paragraph()
    set_para_spacing(sp, before=0, after=4, line=0.6)


def build():
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.1)
    sec.bottom_margin = Cm(2.1)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT_BLACK
    rPr = normal._element.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rFonts.set(qn("w:eastAsia"), "SimSun")
    rPr.insert(0, rFonts)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p_title, before=0, after=8, line=1.2)
    r_t = p_title.add_run("Letter of Response")
    set_run_font(r_t, size_pt=15, bold=True, color=TEXT_BLACK)
    r_t.underline = True

    meta_lines = [
        "[[B:Manuscript ID:]] VT-2026-04032 (Resubmission)",
        "[[B:Revised Title:]] [[U:Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS]]",
        "[[B:Original Title:]] [[I:Priority-Based Coordinated Chassis Control for Multi-Actuator Vehicles via MPC]]",
        "[[B:Journal:]] [[I:IEEE Transactions on Vehicular Technology]]",
    ]
    for ml in meta_lines:
        p = doc.add_paragraph()
        set_para_spacing(p, before=0, after=2, line=1.15)
        add_rich_runs(p, ml, size_pt=10.5)

    add_prose(doc, "Dear Prof. Xiaodong Wu and Reviewers,", before=8, after=4)
    add_prose(
        doc,
        "We sincerely appreciate the Associate Editor and reviewers' constructive comments on our previous submission ([[B:VT-2026-04032]]), which substantially strengthened both the control methodology and experimental verification of this resubmission. The manuscript has been thoroughly revised into [[B:14 pages]] in double-column 10-pt IEEE format (within the 16-page limit). For clarity, major technical additions and modifications are highlighted in [[U:blue]] in the marked-up manuscript, and the corresponding revised excerpts, equations (preserving their exact manuscript numbers), and tables are reproduced directly below.",
        before=2,
        after=6,
    )

    # =========================================================================
    # Section 1: Associate Editor
    # =========================================================================
    add_section_heading(doc, "1  Response to Associate Editor")
    add_comment(
        doc,
        "Overall Comment:",
        "After careful consideration of the reviewers' comments, the decision has been made not to publish this paper in the IEEE Transactions on Vehicular Technology. The control architecture adopted in this manuscript still falls under the conventional hierarchical integrated chassis control framework, and the advantages of the proposed method over existing technologies need to be elaborated. Furthermore, the verification design in the experimental section is insufficient. However, you may take into consideration the comments from the reviewers and re-submit it as a new submission within 120 days. If you choose to resubmit your paper, please refer to this original paper number (VT-2026-04032) when submitting and include a summary of the changes you have made in response to the AE and reviewers. The manuscript will undergo a new review process. Please note that your manuscript (including main body, figures, tables, references, and biosketch) should be in double-columned with fonts no smaller than 10pt in the final IEEE typesetting with maximum page length 16 pages for regular papers.",
    )
    add_prose(
        doc,
        "[[B:Response:]] We thank the Associate Editor for the candid critique and opportunity to resubmit referencing [[B:VT-2026-04032]]. We redesigned the core control mechanisms to address the shortcomings of conventional hierarchical integrated chassis control—replacing heuristic priority scaling with coupled yaw–roll time-to-instability, TTI, risk weight scheduling, while accounting for the dynamic dissipative characteristics and hysteresis constraints of the SAS through an online NFL-GRU damper model that supplies real-time reachable damping-force bounds instead of static suspension bounds—and expanded Section V into four parallel experimental and simulation campaigns: (A) forward and inverse modeling validation of the CDC damper, (B) a 60-km/h fishhook MIL maneuver, (C) an 80-km/h docking-road DLC MIL maneuver with road adhesion dropping from 0.85 to 0.40, and (D) a 90-km/h low-adhesion DLC HIL maneuver at μ = 0.40.",
    )
    add_prose(doc, "On Page 2 (Section I) of the revised manuscript, the main contributions are summarized as follows:")
    add_quote_bullet(
        doc,
        "1.",
        "NFL-GRU Damper Model and Consistent Anti-Roll Feasibility:",
        "Phenomenological nonlinear features paired with two-layer GRU hidden memory enable online endpoint rollouts that supply hysteresis-aware damping bounds to both layers and keep allocated currents dynamically feasible.",
    )
    add_quote_bullet(
        doc,
        "2.",
        "Direction-Aware Coupled Yaw–Roll TTI Metric:",
        "A nonlinear yaw–roll forward rollout detects discrete first boundary crossing and maps TTI via linear saturation and symmetric low-pass filtering, avoiding in-domain instability misses.",
    )
    add_quote_bullet(
        doc,
        "3.",
        "TTI-Scheduled Multi-Actuator Chassis Control Framework:",
        "Embedding online CDC dissipative bounds into an integrated MPC with logarithmic AFS/DYC risk-weight scheduling and corner optimal allocation improves tracking accuracy, rollover safety, and braking smoothness.",
    )
    add_prose(doc, "On Pages 5 and 7 (Sections III-B and III-D), the two core formulations distinguishing the proposed controller from conventional hierarchical frameworks read:")
    add_quote_eq(
        doc,
        [
            "F_{dij}^{l}(k) = min{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },   F_{dij}^{u}(k) = max{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },",
            "F_{dij}^{l}(k) ≤ F_{dij}(k) ≤ F_{dij}^{u}(k)",
        ],
        "(21)",
    )
    add_quote_eq(
        doc,
        ["M_{d}^{max}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{u}(k) − F_{dil}^{l}(k)),     M_{d}^{min}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{l}(k) − F_{dil}^{u}(k))"],
        "(22)",
    )
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} 10^{−η(k)}",
        ],
        "(34)",
    )

    # =========================================================================
    # Section 2: Reviewer #1
    # =========================================================================
    add_section_heading(doc, "2  Response to Reviewer #1", page_break=True)
    add_prose(
        doc,
        "[[B:Response:]] We thank Reviewer #1 for the constructive suggestions, which directly improved our baseline specification, embedded execution profiling, payload/friction validation, dynamic LTR modeling, and weight-scheduling methodology.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-1.",
        "The paper compares the proposed Priority-Based MPC (PMPC) against a \"Standard MPC.\" However, the exact configuration of this standard MPC is not thoroughly detailed. Please provide more information on how the weighting matrices and constraints were set for the standard MPC. Did it use the same objective function without the priority scaling factors (γ)? Clarifying this will make the comparison more convincing.",
    )
    add_prose(
        doc,
        "[[B:Response-1:]] Thank you for highlighting this gap. We replaced the underspecified baseline with three strictly matched controllers—[[B:Fixed-MPC]], [[B:Static-MPC]] adapted from Zeng [[I:et al.]] [32], and [[B:TTI-MPC]]—that share the exact same prediction model, constraints, weighting matrices, and lower-level allocation, isolating solely the risk-scheduling indicator η.",
    )
    add_prose(doc, "On Page 6 (Section III-C) and Page 9 (Section V-B and Table IV) of the revised manuscript, the baseline definitions and complete controller parameters read as follows:")
    add_quote_eq(doc, ["ρ_{0} = max{ |r| / r_{lim}, |α_{r}| / α_{r,lim}, |LTR_{meas}| / 0.80 }"], "(29)")
    add_quote_eq(doc, ["η_{stat,raw} = sat_{[0,1]}( (ρ_{0} − 0.70) / 0.30 )"], "(30)")
    add_quote_text(
        doc,
        "Under CarSim–Simulink model-in-the-loop (MIL) simulation, three controllers are evaluated using identical vehicle parameters, actuator physical limits, and slack scales (Table IV): Fixed-MPC (η_{fixed} ≡ 0), Static-MPC (η_{stat,raw} from (29)–(30) with measured LTR), and TTI-MPC (η_{TTI,raw} from Algorithm 1). Static-MPC and TTI-MPC share the same 30-ms symmetric low-pass filter (28), isolating only the risk indicator across all closed-loop scenarios below.",
    )
    add_three_line_table(
        doc,
        "Table IV (Page 9): Typical Controller Configuration",
        ["Parameter", "FishHook60", "Dock80 / DLC90-μ0.40"],
        [
            ["T_{s} / T_{c} (s)", "0.05 / 0.01", "0.10 / 0.01"],
            ["N_{p} / N_{c}", "12 / 6", "10 / 5"],
            ["[[B:Q]]_{norm}", "[0, 10, 40, 0, 0, 0]", "[0, 0, 10, 0, 50, 20]"],
            ["[[B:R]]_{norm}", "[0.1, 500, 50]", "[100, 200, 0.1]"],
            ["[[B:w]]_{slack}", "[100, 100, 10000, 0.001]", "[2000, 2000, 2000, 2000]"],
            ["μ", "0.90", "0.85 → 0.40 / 0.40"],
        ],
        [4.4, 5.4, 6.2],
        blue_cols={1, 2},
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-2.",
        "The proposed method utilizes a hierarchical MPC framework with a soft-constrained Quadratic Programming (QP) solver and a sampling time of t_{s} = 10 ms. While HIL testing is performed on an NI PXI system, the manuscript lacks quantitative metrics regarding the computational burden. Please include the average and maximum execution times per control cycle to explicitly prove real-time feasibility.",
    )
    add_prose(
        doc,
        "[[B:Response-2:]] Thank you for this suggestion. We deployed the complete control stack onto an NXP S32K144 MCU interfacing over a 500-kbps CAN bus with the NI PXIe-1071/PXIe-8135 real-time target at T_{c} = 10 ms and added per-cycle execution times, QP iteration distributions, and memory footprints.",
    )
    add_prose(doc, "On Pages 11–12 (Section V-D) of the revised manuscript, the HIL computational profiling reads as follows:")
    add_quote_text(
        doc,
        "The bench pairs an NI PXIe-1071 chassis and NI PXIe-8135 real-time controller (running the 1-kHz CarSim and NFL-GRU plant) with an NXP S32K144 automotive MCU over an NI PXI-8513 500-kbps CAN bus at T_{c} = 10 ms. … Across the 12.42-s real-time run in Fig. 19, TTI-MPC averages 5.15 ms and peaks at 8.96 ms (7.13 ms at the 99th percentile), meeting the 10.0-ms deadline at every cycle with zero overruns. By engaging stabilizing authority gradually before constraints tighten, TTI-MPC also lowers average active-set QP iterations to 1.54 (solving in one iteration for 76.3% of steps), whereas Static-MPC suffers abrupt constraint activation and a 10.11-ms overrun at 9.15 s. The deployed firmware occupies 28.5% of Flash and 37.14 KB of 64 KB static SRAM on the S32K144 MCU.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-3.",
        "The vehicle dynamics model relies on fixed parameters (e.g., total mass m = 1860 kg, CG height h_{g} = 0.671 m). In real-world scenarios, passenger payload and cargo can significantly alter these parameters, directly affecting the rollover index (LTR) and stability margins. Please add a discussion or a brief sensitivity analysis on how the proposed PMPC performs under parameter uncertainties.",
    )
    add_prose(
        doc,
        "[[B:Response-3:]] Thank you for this practical point. We updated all nominal parameters in Table I on Page 2 to match the CarSim test vehicle, with total mass m = 1830 kg and CG height h_{g} = 0.676 m, and added a variable-payload sensitivity evaluation in Section V-B under the fishhook maneuver with unmodeled [[B:100, 150, and 200 kg]] roof loads while keeping controller parameters fixed.",
    )
    add_prose(doc, "On Pages 9–10 (Section V-B and Table VI) of the revised manuscript, the payload sensitivity results are reported as follows:")
    add_quote_text(
        doc,
        "Without retuning controller parameters, additional tests are conducted at 100 kg and 200 kg roof loads, as summarized in Table VI. Across all tested payloads, TTI-MPC consistently achieves the smallest peak roll angle and trims overload threshold exceedance at 200 kg by 62.5% over Static-MPC and 89.7% over Fixed-MPC.",
    )
    add_three_line_table(
        doc,
        "Table VI (Page 10): FishHook60 Variable-Payload Rollover Summary (0–8 s)",
        ["Roof Load", "Controller", "φ_{max} (°)", "T_{LTR≥0.80} (s)"],
        [
            ["100 kg", "Fixed-MPC", "4.89", "0.11"],
            ["", "Static-MPC", "4.30", "[[B:0.00]]"],
            ["", "TTI-MPC", "[[B:3.85]]", "[[B:0.00]]"],
            ["150 kg", "Fixed-MPC", "5.72", "0.51"],
            ["", "Static-MPC", "4.80", "0.08"],
            ["", "TTI-MPC", "[[B:4.42]]", "[[B:0.00]]"],
            ["200 kg", "Fixed-MPC", "6.62", "0.87"],
            ["", "Static-MPC", "5.40", "0.24"],
            ["", "TTI-MPC", "[[B:4.77]]", "[[B:0.09]]"],
        ],
        [3.6, 4.4, 4.0, 4.0],
        blue_cols={2, 3},
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-4.",
        "The HIL validation is conducted on a uniform low-adhesion road (μ = 0.4). Extreme driving scenarios often involve varying friction or split-μ conditions. How does the priority-based controller adapt if the road friction coefficient changes dynamically? Discussing the controller's reliance on the friction coefficient and its performance under varying μ would strengthen the paper. Or, I think more driving scenarios should be verified to further support the priority claim and the robustness of the controller.",
    )
    add_prose(
        doc,
        "[[B:Response-4:]] Thank you for this suggestion. We integrated an online EKF road-friction estimator and added a docking-road DLC MIL maneuver alongside the fishhook maneuver and the low-adhesion DLC HIL maneuver. Split-μ experiments are outside the current validation set and are planned for future proving-ground tests in Section VI on Page 13.",
    )
    add_prose(doc, "On Pages 4, 6–7, and 10–11 (Sections III-A, III-C, IV-B, and V-C) of the revised manuscript, the μ-adaptive constraints and docking test results read as follows:")
    add_quote_eq(
        doc,
        [
            "|r| ≤ r_{max},     |(v_{y} − l_{r}r) / v_{x}| ≤ α_{r,max}",
            "r_{max} = μg / v_{x},     α_{r,max} = arctan( 3μF_{zr} / |C_{αr}| )",
        ],
        "(11)",
    )
    add_quote_eq(doc, ["F_{xij}^{u} = min{ T_{bij}^{max} / R_{e}, F_{xij}^{ell} }"], "(18)")
    add_quote_eq(doc, ["r_{lim} = 0.85 μg / v_{x},     α_{r,lim} = 0.85 arctan( 3μF_{zr} / |C_{αr}| )"], "(24)")
    add_quote_eq(doc, ["[[B:Γ]]_{b} = (R_{e}μ)^{−2} diag( F_{z,fl}^{−2}, F_{z,rl}^{−2}, F_{z,fr}^{−2}, F_{z,rr}^{−2} )"], "(37)")
    add_quote_text(
        doc,
        "[[B:Section V-C (Pages 10–11):]] An online extended Kalman filter (EKF) estimates the road adhesion coefficient μ̂ in real time for all controllers without artificial filter delays. As shown in Fig. 14, μ̂ remains steady without straight-line drift and converges rapidly to the true low-adhesion level once lateral excitation develops past X = 80 m. … By predicting trajectory divergence along the unassisted yaw–roll rollout, TTI-MPC activates η_{TTI} proactively before tire saturation, curbing excessive steering through R_{Δδ} while unlocking smooth DYC yaw stabilization; once the return stroke stabilizes inward, η_{TTI} rapidly decays to zero in Fig. 16(c). As a result, TTI-MPC lowers lateral RMS error by 19.4% over Static-MPC and 59.3% over Fixed-MPC, reduces peak front-wheel angle by 31.4% and peak braking yaw moment by 17.2% relative to Static-MPC, and eliminates residual tail drag.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-5.",
        "In Equation (23), the predicted Lateral Load Transfer Ratio is formulated under the assumption of quasi-static roll dynamics. Given that the Double Lane Change is a highly transient and aggressive maneuver, please justify why the quasi-static assumption is sufficient here, and discuss whether ignoring transient roll damping forces might lead to underestimating the rollover risk.",
    )
    add_prose(
        doc,
        "[[B:Response-5:]] Thank you for this suggestion. We replaced the quasi-static formula with the dynamic LTR formulation incorporating (mh_{g} − m_{s}h_{s})a_{y} and transient damping moment M_{d}, and verified it against high-fidelity CarSim truth.",
    )
    add_prose(doc, "On Pages 4, 6, and 9–10 (Sections III-A, III-C, and V-B) of the revised manuscript, the dynamic LTR formulation and validation read as follows:")
    add_quote_eq(doc, ["LTR_{p} = (2 / (mgt_{w})) [ (mh_{g} − m_{s}h_{s})a_{y} + K_{t}φ + M_{d} ]"], "(12)")
    add_quote_eq(doc, ["|LTR_{p}(k)| ≤ LTR_{m}"], "(13)")
    add_quote_text(
        doc,
        "[[B:Section III-C (Page 6):]] For the roll channel, evaluating (12) with M_{d} = 0 along the unassisted trajectory yields the dynamic load transfer ratio LTR and normalized criterion ρ_{roll} = |LTR| / LTR_{m}.",
    )
    add_quote_text(
        doc,
        "[[B:Section V-B (Pages 9–10):]] Because (12) accounts directly for the anti-roll damping moment M_{d} and lateral acceleration dynamics rather than relying on quasi-static roll angle alone, LTR_{p} matches CarSim ground truth closely (R^{2} = 0.9933) and delivers clear anticipation lead at |LTR| = 0.65, reducing prediction error by 61.0% relative to omitting M_{d} and by 82.9% relative to the quasi-static estimate.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-6.",
        "The paper utilizes the Fiala tire model modified with a friction ellipse factor η to account for combined longitudinal and lateral forces. While computationally efficient, this approach may lack accuracy in extreme combined-slip regions compared to the Pacejka Magic Formula. Please comment on the fidelity of this tire model during simultaneous heavy braking and aggressive steering.",
    )
    add_prose(
        doc,
        "[[B:Response-6:]] Thank you for this comment. All MIL and HIL plants run CarSim's empirical combined-slip tire model, while the embedded controller uses the analytical Fiala model for tangent re-linearization alongside per-wheel friction-ellipse bounds in Eq. (18) and a 0.85 yaw-envelope safety shrinkage in Eq. (24).",
    )
    add_prose(doc, "On Pages 3–4 and 6 (Sections II-A2, II-B, III-A, and III-C) of the revised manuscript, these equations are presented as follows:")
    add_quote_eq(
        doc,
        [
            "F_{y} = −C_{α}z + (C_{α}^{2} / (3μF_{z})) |z|z − (C_{α}^{3} / (27(μF_{z})^{2})) z^{3},   |α| ≤ α_{sl}",
            "F_{y} = −μF_{z} sgn α,   otherwise",
        ],
        "(5)",
    )
    add_quote_eq(doc, ["F_{xij}^{u} = min{ T_{bij}^{max} / R_{e}, F_{xij}^{ell} }"], "(18)")
    add_quote_text(
        doc,
        "where F_{xij}^{ell} = √(max{0, (μF_{zij})^{2} − F_{yij}^{2}}) is the friction-ellipse longitudinal force reserve. Tangent-linearizing (5) at the current operating point gives F_{yi} ≈ C̄_{i}α_{i} + F_{yi}^{0}. For the yaw channel [in the TTI rollout], the theoretical envelope is scaled by 0.85 to preserve a critical-saturation margin:",
    )
    add_quote_eq(doc, ["r_{lim} = 0.85 μg / v_{x},     α_{r,lim} = 0.85 arctan( 3μF_{zr} / |C_{αr}| )"], "(24)")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-7.",
        "Table 3 lists the parameters for the MPC, including the weighting matrices Q, R, W_{ε}, W_{γ}. The penalty weights for the priority scaling factors W_{γ,DB} and W_{γ,MR} span several orders of magnitude. Please briefly explain the tuning methodology. Was this a heuristic trial-and-error process, or is there a systematic guideline for selecting these weights to guarantee the desired actuator hierarchy?",
    )
    add_prose(
        doc,
        "[[B:Response-7:]] We agree that the original multi-decade W_{γ} penalties relied on manual tuning. We removed [[B:γ]] and W_{γ} altogether, normalized the state, control, and slack weights in Table IV according to physical channel scales, anchored the TTI warning threshold T_{th} = 0.40 s to the 0.20-s brake buildup lag [33] and body roll quarter period followed by a 30-ms symmetric low-pass filter, and scheduled AFS and DYC incremental weights online via Eq. (34).",
    )
    add_prose(doc, "On Pages 6–7 (Sections III-C and III-D) of the revised manuscript, this systematic scheduling law reads as follows:")
    add_quote_eq(doc, ["η_{raw}(TTI) = sat_{[0,1]}( (T_{th} − TTI) / (T_{th} − T_{min}) )"], "(27)")
    add_quote_text(
        doc,
        "where T_{min} = 0.10 s defines the full-intervention ceiling and T_{th} = 0.40 s sets the warning activation threshold anchored to the 0.20-s brake buildup lag [33] and body roll quarter period. Because discrete rollout crossings in (26) jump in increments of Δt = 0.01 s, a symmetric 30-ms first-order low-pass filter is applied identically to both the TTI scheduler and the static-envelope baseline at the control rate T_{c} = 0.01 s:",
    )
    add_quote_eq(doc, ["η(k) = a_{lpf}η(k − 1) + (1 − a_{lpf})η_{raw}(k)"], "(28)")
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} 10^{−η(k)}",
        ],
        "(34)",
    )
    add_quote_text(
        doc,
        "At η → 0, both weights remain at their nominal baselines, favoring AFS tracking while suppressing unnecessary braking; at η → 1, R_{M_{z}} drops by one order of magnitude to release DYC stabilization authority, while R_{Δδ} increases by one order of magnitude to curb excessive front-wheel steering near tire-adhesion saturation, without altering other weights or safety constraints.",
    )

    # =========================================================================
    # Section 3: Reviewer #2
    # =========================================================================
    add_section_heading(doc, "3  Response to Reviewer #2", page_break=True)
    add_comment(
        doc,
        "Overall Comment:",
        "This paper presents a hierarchical MPC framework to resolve conflicts between safety boundaries and tracking performance. The topic is interesting, but the reviewer raises several concerns that need to be addressed to enhance the quality and clarity of the manuscript.",
    )
    add_prose(doc, "[[B:Response:]] We thank Reviewer #2 for the encouraging assessment and practical engineering questions. Each comment has been addressed directly below.")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-1.",
        "The proposed PMPC framework assumes the availability of all vehicle states, including the vehicle sideslip angle, roll angle, and tire forces, for the state-space model in Equation (16). In practical applications, states like sideslip angle and tire forces are notoriously difficult and expensive to measure directly, requiring the use of state estimators or observers. Please discuss how robust the proposed priority-based controller is to state estimation errors, phase lags, or sensor noise. Adding a brief simulation case with injected measurement noise would greatly strengthen the practical applicability of the paper.",
    )
    add_prose(
        doc,
        "[[B:Response-1:]] Thank you for raising this practical concern. Axle lateral tire forces are now evaluated internally from the tangent-linearized Fiala model in Section II-B on Page 3 without requiring wheel-force sensors, and robustness against dynamic estimation convergence and communication delay is evaluated under online EKF friction estimation in the docking-road DLC maneuver in Section V-C and 10-ms CAN-loop MCU delay in Controller-HIL in Section V-D. A dedicated simulation campaign with stochastic sensor-noise injection paired with a full sideslip and roll state observer is not included in the current study and is planned alongside proving-ground vehicle tests in Section VI on Page 13.",
    )
    add_prose(doc, "On Pages 10–11 and 13 (Sections V-C and VI) of the revised manuscript, the online estimation results and future work scope read as follows:")
    add_quote_text(
        doc,
        "[[B:Section V-C (Pages 10–11):]] An online extended Kalman filter (EKF) estimates the road adhesion coefficient μ̂ in real time for all controllers without artificial filter delays. As shown in Fig. 14, μ̂ remains steady without straight-line drift and converges rapidly to the true low-adhesion level once lateral excitation develops past X = 80 m.",
    )
    add_quote_text(
        doc,
        "[[B:Section VI (Page 13):]] Future work will pursue proving-ground vehicle tests and formal closed-loop stability analysis under model mismatch.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-2.",
        "Equation (35) accounts for the maximum actuation rates (slew rates) of the steering, braking, and suspension systems, the manuscript does not appear to explicitly model the pure time delays inherent to these heterogeneous actuators. For instance, hydraulic differential braking typically exhibits a larger time delay compared to active front steering or magneto-rheological dampers. How does the MPC prediction model account for these varying actuator delays? Please discuss whether ignoring these delays could lead to phase-margin reduction or instability during high-frequency emergency maneuvers.",
    )
    add_prose(
        doc,
        "[[B:Response-2:]] Thank you for this observation. Damper valve pressure-buildup lag and hysteresis are embedded directly in the 10-ms NFL-GRU bound rollouts Ω_{k}, brake-buildup lag is compensated preemptively by anchoring the TTI warning threshold T_{th} = 0.40 s to the nominal 0.20-s braking buildup time [33], and actuator slew-rate bounds Eq. (15) limit step increments. Explicit hydraulic pure-delay dynamics in the virtualized-actuator HIL bench were not modeled and are planned for future proving-ground vehicle tests in Section VI on Page 13.",
    )
    add_prose(doc, "On Pages 4–6 (Sections III-A, III-B, and III-C) of the revised manuscript, these mechanisms read as follows:")
    add_quote_eq(doc, ["|Δ[[B:u]](k)| ≤ Δ[[B:u]]_{max},     Δ[[B:u]]_{max} = T_{c} [ Δδ̇_{max}, Ṁ_{z,max}, Ṁ_{d,max} ]^{T}"], "(15)")
    add_quote_text(
        doc,
        "[[B:Section III-B (Page 5):]] Because the online NFL-GRU rollouts already embed hysteresis, pressure buildup, and valve-response feasibility in Ω_{k}, no separate anti-roll first-order lag state is required in the upper-level predictor.",
    )
    add_quote_text(doc, "[[B:Section III-C (Pages 6–7):]]")
    add_quote_eq(doc, ["η_{raw}(TTI) = sat_{[0,1]}( (T_{th} − TTI) / (T_{th} − T_{min}) )"], "(27)")
    add_quote_text(
        doc,
        "where T_{min} = 0.10 s defines the full-intervention ceiling and T_{th} = 0.40 s sets the warning activation threshold anchored to the 0.20-s brake buildup lag [33] and body roll quarter period. … Under a transient half-sine steering pulse from straight driving in Fig. 4(b), η_{TTI} rises 0.07 s ahead of η_{stat} to reserve brake buildup time and releases 0.04 s earlier upon lane recovery, eliminating trailing false braking.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-3.",
        "The semi-active suspension is heavily utilized in the proposed strategy to generate anti-roll moments and regulate vertical load transfer, which successfully expands the stable handling region. However, the primary function of SAS in commercial vehicles is often to isolate road disturbances and ensure passenger ride comfort. Please comment on the trade-off between roll safety and ride comfort (e.g., vertical sprung mass acceleration, suspension deflection) during the intervention of the PMPC. Does the controller inadvertently degrade ride comfort to unacceptable levels when prioritizing stability, or is this degradation negligible during the short duration of the maneuver?",
    )
    add_prose(
        doc,
        "[[B:Response-3:]] Thank you for this question. This work addresses brief emergency limit-handling maneuvers where roll and yaw safety take priority over vertical vibration isolation, while corner damping-increment smoothing with ρ_{c} = 0.05 in Eq. (38) and hysteresis-aware bounds cut valve-current slew by 58.4% in Table V. Vertical road-roughness excitation and heave/pitch ride-comfort metrics are neglected in the current 3-DOF scope in Section II-A on Page 2.",
    )
    add_prose(doc, "On Pages 1, 2, 8, and 10 (Sections I, II-A, IV-C, and Table V) of the revised manuscript, the modeling scope, allocation smoothing, and current-slew results read as follows:")
    add_quote_text(
        doc,
        "[[B:Section I (Page 1):]] Zhang [[I:et al.]] [18] embedded velocity-dependent semi-active bounds into adaptive MPC for vertical ride comfort, without addressing coupled yaw–roll limit handling with AFS and DYC.",
    )
    add_quote_text(
        doc,
        "[[B:Section II-A (Page 2):]] Unsprung roll inertia, crosswind, and heave/pitch–cornering-stiffness coupling are neglected; path-error dynamics assume a small heading error.",
    )
    add_quote_eq(
        doc,
        ["min_{[[B:u]]_{CDC}} J_{CDC} = ‖ [[B:B]]_{c}[[B:u]]_{CDC} − M_{d}^{ref} ‖^{2} + ρ_{d}[[B:u]]_{CDC}^{T}[[B:Γ]]_{d}[[B:u]]_{CDC} + ρ_{c}‖ [[B:u]]_{CDC} − [[B:u]]_{CDC}^{−} ‖^{2}"],
        "(38)",
    )
    add_quote_text(
        doc,
        "[[B:Section V-B (Page 10):]] By updating Ω_{k} from live GRU states, NFL-GRU eliminates upper-level bound excess, cuts closed-loop moment and corner force-tracking errors substantially, and reduces current slew by 58.4% without oscillatory valve switching.",
    )
    add_three_line_table(
        doc,
        "Table V (Page 10): CDC Feasible-Region Ablation in FishHook60-c150",
        ["Metric", "Static-LUT", "NFL-GRU (Proposed)"],
        [
            ["M_{d}^{ref} excess > 10 N·m (%)", "60.25", "[[B:0.00]]"],
            ["Closed-loop M_{d} RMSE (N·m)", "149.2", "[[B:59.8]]"],
            ["Corner F_{d} RMSE (N)", "122.7", "[[B:49.9]]"],
            ["Current slew RMS(ΔI) (A)", "0.507", "[[B:0.211]]"],
        ],
        [6.8, 4.4, 4.8],
        blue_cols={1, 2},
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-4.",
        "In the hierarchical control structure, the upper-level MPC calculates the generalized virtual control commands, which are subsequently allocated by lower-level QPs. Since the lower-level QPs also enforce strict physical constraints (e.g., the friction circle limits in Equation (29)), there is a risk that the lower level cannot fully realize the upper-level commands. How does the proposed framework handle this potential command truncation? Please clarify if there is any feedback mechanism to inform the upper-level MPC when the lower-level actuators are saturated.",
    )
    add_prose(
        doc,
        "[[B:Response-4:]] Thank you for raising this architectural consistency point. In handling the M_{z} constraint, the upper-level MPC already incorporates a real-time feedback mechanism that updates the friction-ellipse yaw-moment bounds M_{z}^{min} and M_{z}^{max} via Eqs. (18)–(20) using current vertical loads, lateral tire forces, and steering angle. Together with the AFS steering bounds Δδ^{min} and Δδ^{max} in Eq. (16) and the live 10-ms NFL-GRU corner bounds Ω_{k} = [M_{d}^{min}(k), M_{d}^{max}(k)] in Eqs. (21)–(22), these exact lower-level physical feasible regions are enforced directly in the upper-level MPC box constraint Eq. (33), while the suspension inverse Eq. (40) interpolates between those exact same endpoints.",
    )
    add_prose(doc, "On Pages 4–5 and 7–8 (Sections III-A, III-B, III-D, and IV-C) of the revised manuscript, the consistent constraints and inverse mapping read:")
    add_quote_eq(doc, ["Δδ^{min} = max{ −Δδ_{lim}, δ_{min} − δ_{d} },     Δδ^{max} = min{ Δδ_{lim}, δ_{max} − δ_{d} }"], "(16)")
    add_quote_eq(doc, ["[[B:b]] = [ b_{fl}, b_{rl}, b_{fr}, b_{rr} ] = [ (t_{w}/2)cosδ − l_{f}sinδ, t_{w}/2, −(t_{w}/2)cosδ − l_{f}sinδ, −t_{w}/2 ]"], "(19)")
    add_quote_eq(doc, ["M_{z}^{min} = ∑_{ij} min(0, b_{ij})F_{xij}^{u},     M_{z}^{max} = ∑_{ij} max(0, b_{ij})F_{xij}^{u}"], "(20)")
    add_quote_eq(
        doc,
        [
            "F_{dij}^{l}(k) = min{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },   F_{dij}^{u}(k) = max{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },",
            "F_{dij}^{l}(k) ≤ F_{dij}(k) ≤ F_{dij}^{u}(k)",
        ],
        "(21)",
    )
    add_quote_eq(doc, ["M_{d}^{max}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{u}(k) − F_{dil}^{l}(k)),     M_{d}^{min}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{l}(k) − F_{dil}^{u}(k))"], "(22)")
    add_quote_eq(doc, ["[[B:u]]_{min}(k) = [ Δδ^{min}, M_{z}^{min}, M_{d}^{min}(k) ]^{T},     [[B:u]]_{max}(k) = [ Δδ^{max}, M_{z}^{max}, M_{d}^{max}(k) ]^{T}"], "(33)")
    add_quote_eq(doc, ["I_{ij}(k) = I_{min} + (I_{max} − I_{min}) sat_{[0,1]}(λ_{ij}(k)),     λ_{ij}(k) = (F_{des,ij}(k) − F_{ij}^{I_{min}}(k)) / (F_{ij}^{I_{max}}(k) − F_{ij}^{I_{min}}(k))"], "(40)")
    add_prose(
        doc,
        "Bench tests confirm inverse consistency of R^{2} = 0.9969 over the validation window and R^{2} = 0.9932 over the active segment on Page 9, while the closed-loop fishhook maneuver achieves zero upper-level bound excess versus 60.25% for Static-LUT in Table V on Page 10.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-5.",
        "In Section III-A, a First-Order Hold (FOH) discretization is applied to the continuous system to obtain Equation (17). In standard digital control implementations, a Zero-Order Hold (ZOH) is typically assumed since the control input from the ECU remains constant over the sampling interval. Please clarify the rationale behind choosing FOH over ZOH for this specific MPC formulation. Does the physical hardware actually interpolate the control signal linearly between steps, or is this a mathematical choice to improve prediction accuracy?",
    )
    add_prose(
        doc,
        "[[B:Response-5:]] Thank you for catching this mismatch. Because the MCU updates piecewise-constant commands over the CAN bus at each cycle, we replaced first-order hold with standard zero-order hold discretization.",
    )
    add_prose(doc, "On Page 3 (Section III-A) of the revised manuscript, the discrete augmented predictor reads as follows:")
    add_quote_text(
        doc,
        "The continuous model (8) is discretized by zero-order hold at the prediction step T_{s}, yielding ([[B:A]]_{d}, [[B:B]]_{d}, [[B:D]]_{d}), while the control input is updated at the control period T_{c} = 0.01 s. Defining the augmented state [[B:ζ]](k) = [ [[B:ξ]]^{T}(k), [[B:u]]^{T}(k − 1) ]^{T} ∈ ℝ^{9} and the control increment Δ[[B:u]](k) = [[B:u]](k) − [[B:u]](k − 1) gives",
    )
    add_quote_eq(doc, ["[[B:ζ]](k + 1) = Ã[[B:ζ]](k) + B̃Δ[[B:u]](k) + D̃[[B:w]](k)"], "(10)")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-6.",
        "More driving case should be added for further verifying the dynamic performance. A high-speed DLC is not enough.",
    )
    add_prose(
        doc,
        "[[B:Response-6:]] Thank you for this suggestion. Section V on Pages 8–12 now validates the framework across four distinct test campaigns: CDC damper bench characterization and bound-endpoint inverse validation in Section V-A and Table III; variable-payload fishhook rollover prevention MIL tests with static-bound ablation in Section V-B and Tables V–VI; docking-road DLC MIL testing under an abrupt adhesion drop with online EKF friction estimation in Section V-C; and real-time S32K144 Controller-HIL validation under the low-adhesion DLC maneuver in Section V-D and Table VII.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-7.",
        "Please showcase the QP solver and its efficiency to get the global solution.",
    )
    add_prose(
        doc,
        "[[B:Response-7:]] Thank you for this comment. Both the upper-level MPC QP in Eqs. (31)–(32d) and the four-variable lower-level allocation QPs in Eqs. (36) and (38) are strictly convex QPs in their decision variables, guaranteeing a unique global optimum. On the NXP S32K144 MCU, the embedded active-set QP solver averages 1.54 iterations, solves in a single iteration for 76.3% of steps, and averages 5.15 ms per cycle with zero deadline overruns.",
    )
    add_prose(doc, "On Page 7 (Section III-D) and Page 12 (Section V-D) of the revised manuscript, the QP formulation and embedded solver statistics read as follows:")
    add_quote_eq(
        doc,
        ["min_{[[B:z]]} J = ∑_{j=1}^{N_{p}} ‖ [[B:ξ]](k + j) − [[B:ξ]]_{ref}(k + j) ‖_{[[B:Q]]}^{2} + ∑_{j=0}^{N_{c}−1} ‖ Δ[[B:u]](k + j) ‖_{[[B:R]]}^{2} + ∑_{i∈I} w_{i}s_{i}"],
        "(31)",
    )
    add_quote_text(doc, "subject to")
    add_quote_eq(doc, ["[[B:ζ]](k + j + 1) = Ã[[B:ζ]](k + j) + B̃Δ[[B:u]](k + j) + D̃[[B:w]](k + j)"], "(32a)")
    add_quote_eq(doc, ["|Δ[[B:u]](k + j)| ≤ Δ[[B:u]]_{max}^{(j)},   j = 0, …, N_{c} − 1"], "(32b)")
    add_quote_eq(doc, ["[[B:u]]_{min}(k) ≤ [[B:u]](k + j) ≤ [[B:u]]_{max}(k),   j = 0, …, N_{c} − 1"], "(32c)")
    add_quote_eq(
        doc,
        [
            "|r(k + j)| ≤ r_{max} + ε_{r}s_{r},     |α_{r}(k + j)| ≤ α_{r,max} + ε_{α}s_{α}",
            "|LTR_{p}(k + j)| ≤ LTR_{m} + ε_{LTR}s_{LTR},     |e_{y,c}(k + j)| ≤ e_{y,m} − Δd + ε_{e}s_{env}   (j = 1, …, N_{p})",
        ],
        "(32d)",
    )
    add_quote_text(
        doc,
        "[[B:Section V-D (Page 12):]] Across the 12.42-s real-time run in Fig. 19, TTI-MPC averages 5.15 ms and peaks at 8.96 ms (7.13 ms at the 99th percentile), meeting the 10.0-ms deadline at every cycle with zero overruns. By engaging stabilizing authority gradually before constraints tighten, TTI-MPC also lowers average active-set QP iterations to 1.54 (solving in one iteration for 76.3% of steps), whereas Static-MPC suffers abrupt constraint activation and a 10.11-ms overrun at 9.15 s.",
    )

    # =========================================================================
    # Section 4: Reviewer #3
    # =========================================================================
    add_section_heading(doc, "4  Response to Reviewer #3", page_break=True)
    add_comment(
        doc,
        "Overall Comment:",
        "This manuscript proposes a coordinated chassis control strategy for multi actuator electric vehicles, equipped with active front wheel steering, semi-active suspension, and differential braking systems. The upper layer adopts the MPC framework to coordinate anti rollover, side deviation suppression, and path tracking tasks; The lower layer maps the expected front wheel lateral force, braking yaw moment, and anti-roll moment to steering, braking, and magnetorheological damper control commands. This topic is within the scope of this journal and has practical engineering value for integrated chassis control under extreme maneuvering conditions. However, there are still issues with the mechanism, validation, and implementation evidence in the current manuscript. Therefore, this manuscript has not yet met the publication requirements. The following opinions are provided for the author's reference in future revisions.",
    )
    add_prose(doc, "[[B:Response:]] We sincerely thank Reviewer #3 for the detailed technical critique. Every point has been carefully addressed and is answered self-containedly below.")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-1.",
        "The overall framework still belongs to the traditional hierarchical integrated chassis control structure: the upper level controller calculates the generalized control objective, and the lower level assigns it to the steering, braking, and suspension actuators. Based on MPC, relaxation variable relaxation, AFS/DYC coordination, semi-active suspension control, and QP based actuator allocation, they have been widely discussed in existing vehicle stability research.",
    )
    add_prose(
        doc,
        "[[B:Response-1:]] Thank you for this candid critique. We replaced static damper bounds and heuristic priority scaling with two new core mechanisms. First, the NFL-GRU damper model executes online endpoint rollouts for hysteresis-aware dynamic dissipative bounds in Eqs. (21)–(22) and Table III, paired with an exact bound-endpoint inverse in Eq. (40). Second, a four-state nonlinear yaw–roll TTI metric in Eqs. (23)–(28) drives online AFS and DYC weight scheduling via Eq. (34).",
    )
    add_prose(doc, "On Page 8 (Table III) and Page 10 (Table V) of the revised manuscript, the damper-model benchmark and closed-loop bound ablation establish the measurable gain over static baselines:")
    add_quote_text(
        doc,
        "As summarized in Table III, NFL-GRU achieves the lowest pooled NRMSE and RMSE without multi-substep ODE integration. … By updating Ω_{k} from live GRU states, NFL-GRU eliminates upper-level bound excess, cuts closed-loop moment and corner force-tracking errors substantially, and reduces current slew by 58.4% without oscillatory valve switching.",
    )
    add_three_line_table(
        doc,
        "Table III (Page 8): CDC Damper Model Comparison Under Matched Parameter Budget",
        ["Model", "NRMSE (%)", "RMSE (N)", "Parameters"],
        [
            ["NFL-GRU (Proposed)", "[[B:10.00]]", "[[B:46.44]]", "2073"],
            ["NFL-MLP", "11.62", "53.93", "2065"],
            ["NLCSNN [44]", "12.58", "58.44", "2076"],
        ],
        [5.4, 3.4, 3.4, 3.8],
        blue_cols={1, 2, 3},
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-2.",
        "The MPC problem is constructed as a soft constrained quadratic programming problem with slack variables. Although a large penalty weight has been set, it does not guarantee mathematically that anti rollover, side deviation, or lane boundary constraints will always be rigidly satisfied.",
    )
    add_prose(
        doc,
        "[[B:Response-2:]] We fully agree that soft-constrained MPC does not mathematically guarantee rigid satisfaction of physical state bounds. We removed overstated claims such as \"guarantees rollover prevention,\" reported empirical threshold exposure transparently in Table VI, specifically 0.00 s at 100 and 150 kg and 0.09 s at 200 kg, and explicitly placed formal closed-loop stability analysis under model mismatch in our future work in Section VI on Page 13:",
    )
    add_quote_text(doc, "Future work will pursue proving-ground vehicle tests and formal closed-loop stability analysis under model mismatch.")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-3.",
        "In equation (38c), the (γ) factor is used to scale the allowable operating range of the actuator, while the objective function penalizes its use. However, labeling it as an activation factor in Figure 10 may be misleading, as this scaling factor represents available control permissions rather than actual actuator instructions or energy utilization.",
    )
    add_prose(
        doc,
        "[[B:Response-3:]] Thank you for catching this conceptual ambiguity. We completely eliminated the scaling factor [[B:γ]], old constraint (38c), and old Fig. 10, replacing them with the normalized risk factor η ∈ [0, 1] that directly schedules incremental cost weights inside the convex MPC on Page 7 in Section III-D:",
    )
    add_quote_eq(
        doc,
        ["min_{[[B:z]]} J = ∑_{j=1}^{N_{p}} ‖ [[B:ξ]](k + j) − [[B:ξ]]_{ref}(k + j) ‖_{[[B:Q]]}^{2} + ∑_{j=0}^{N_{c}−1} ‖ Δ[[B:u]](k + j) ‖_{[[B:R]]}^{2} + ∑_{i∈I} w_{i}s_{i}"],
        "(31)",
    )
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} 10^{−η(k)}",
        ],
        "(34)",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-4.",
        "The manuscript claims that the control target levels are: anti rollover, side deviation suppression, and path tracking. However, the relaxation penalty weight of the lateral error constraint in Table IV is greater than the LTR penalty weight. If the lateral error represents lane keeping safety rather than ordinary path tracking performance, then this should be clearly distinguished in the formula and discussion.",
    )
    add_prose(
        doc,
        "[[B:Response-4:]] Thank you for pointing out this inconsistency. We now explicitly separate quadratic path-tracking error minimization in Eq. (31) from four-corner rectangular road-boundary safety constraints in Eq. (14), which are softened by s_{env} in Eq. (32d), and updated the normalized slack weights in Table IV on Page 9 to [2000, 2000, 2000, 2000] in the DLC maneuver and [100, 100, 10000, 0.001] in the fishhook maneuver so rollover safety dominates under rollover maneuvers.",
    )
    add_prose(doc, "On Pages 4 and 7 (Sections III-A and III-D) of the revised manuscript, the road-boundary safety constraint reads as follows:")
    add_quote_eq(
        doc,
        [
            "e_{y,min} + Δd ≤ e_{y} + a_{f}e_{ψ} − κa_{f}^{2}/2 ≤ e_{y,max} − Δd",
            "e_{y,min} + Δd ≤ e_{y} − a_{r}e_{ψ} − κa_{r}^{2}/2 ≤ e_{y,max} − Δd",
        ],
        "(14)",
    )
    add_quote_text(doc, "where Δd = W_{v}/2 + e_{s} combines the vehicle half-width W_{v}/2 and road-boundary safety margin e_{s}.")
    add_quote_eq(
        doc,
        [
            "|r(k + j)| ≤ r_{max} + ε_{r}s_{r},     |α_{r}(k + j)| ≤ α_{r,max} + ε_{α}s_{α}",
            "|LTR_{p}(k + j)| ≤ LTR_{m} + ε_{LTR}s_{LTR},     |e_{y,c}(k + j)| ≤ e_{y,m} − Δd + ε_{e}s_{env}   (j = 1, …, N_{p})",
        ],
        "(32d)",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-5.",
        "For the extreme working conditions claimed in the article, the mechanisms of rollover and tire force have been simplified to a greater extent. The predicted LTR in equation (24) is based on a quasi-static expression, using only roll angle and suspension anti roll moment, while the test condition is a double lane condition at 100 km/h on a low adhesion road surface, which may involve strong transient roll dynamics. The author should compare the predicted LTR used in the controller with the LTR output of the high fidelity CarSim model and provide the prediction error.",
    )
    add_prose(
        doc,
        "[[B:Response-5:]] Thank you for this suggestion. We upgraded the controller LTR model to the dynamic expression Eq. (12) incorporating (mh_{g} − m_{s}h_{s})a_{y} and transient damping moment M_{d}, and benchmarked it directly against high-fidelity CarSim truth on Pages 9–10 in Section V-B and Fig. 9(b):",
    )
    add_quote_eq(doc, ["LTR_{p} = (2 / (mgt_{w})) [ (mh_{g} − m_{s}h_{s})a_{y} + K_{t}φ + M_{d} ]"], "(12)")
    add_quote_text(
        doc,
        "Because (12) accounts directly for the anti-roll damping moment M_{d} and lateral acceleration dynamics rather than relying on quasi-static roll angle alone, LTR_{p} matches CarSim ground truth closely (R^{2} = 0.9933) and delivers clear anticipation lead at |LTR| = 0.65, reducing prediction error by 61.0% relative to omitting M_{d} and by 82.9% relative to the quasi-static estimate.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-6.",
        "The lower level allocation still lacks important feasibility considerations for actuators, such as insufficient discussion of wheel slip ratio and ABS/ESC intervention in brake allocation. The MR shock absorber allocation uses velocity related weights, and singularity may occur when the shock absorber velocity approaches zero.",
    )
    add_prose(
        doc,
        "[[B:Response-6:]] Thank you for identifying this singularity. Zero-velocity singularity in semi-active damper allocation is eliminated by replacing velocity-inverse weights with the normalized dynamic force-range matrix [[B:Γ]]_{d} in Eq. (39) and holding the previous current whenever |F_{ij}^{I_{max}} − F_{ij}^{I_{min}}| ≤ 10^{−6} N near zero velocity per Eq. (40). In braking allocation, per-wheel friction-ellipse limits in Eq. (18) and adhesion-weighted effort allocation in Eqs. (36)–(37) protect lightly loaded wheels; explicit wheel-slip ratio regulation and hardware ABS/ESC arbitration are not modeled in the current virtualized-actuator layer and will be integrated in future proving-ground vehicle tests in Section VI on Page 13.",
    )
    add_prose(doc, "On Pages 7–8 (Sections IV-B and IV-C) of the revised manuscript, the lower-level allocation equations read as follows:")
    add_quote_eq(
        doc,
        ["min_{0≤[[B:u]]_{DB}≤[[B:u]]_{DB}^{max}} J_{DB} = ‖ [[B:B]]_{m}[[B:u]]_{DB} − M_{z}^{ref} ‖^{2} + ρ_{m}[[B:u]]_{DB}^{T}[[B:Γ]]_{b}[[B:u]]_{DB} + ρ_{b}‖ [[B:u]]_{DB} − [[B:u]]_{DB}^{−} ‖^{2}"],
        "(36)",
    )
    add_quote_eq(doc, ["[[B:Γ]]_{b} = (R_{e}μ)^{−2} diag( F_{z,fl}^{−2}, F_{z,rl}^{−2}, F_{z,fr}^{−2}, F_{z,rr}^{−2} )"], "(37)")
    add_quote_eq(
        doc,
        ["min_{[[B:u]]_{CDC}} J_{CDC} = ‖ [[B:B]]_{c}[[B:u]]_{CDC} − M_{d}^{ref} ‖^{2} + ρ_{d}[[B:u]]_{CDC}^{T}[[B:Γ]]_{d}[[B:u]]_{CDC} + ρ_{c}‖ [[B:u]]_{CDC} − [[B:u]]_{CDC}^{−} ‖^{2}"],
        "(38)",
    )
    add_quote_eq(doc, ["[[B:Γ]]_{d} = c diag( s_{fl}^{−2}, s_{rl}^{−2}, s_{fr}^{−2}, s_{rr}^{−2} ),     s_{ij} = F_{dij}^{u} − F_{dij}^{l}"], "(39)")
    add_quote_eq(doc, ["I_{ij}(k) = I_{min} + (I_{max} − I_{min}) sat_{[0,1]}(λ_{ij}(k)),     λ_{ij}(k) = (F_{des,ij}(k) − F_{ij}^{I_{min}}(k)) / (F_{ij}^{I_{max}}(k) − F_{ij}^{I_{min}}(k))"], "(40)")
    add_quote_text(doc, "holding the previous current when |F_{ij}^{I_{max}} − F_{ij}^{I_{min}}| ≤ 10^{−6} N near zero velocity.")

    add_divider(doc)
    add_comment(
        doc,
        "Comment-7.",
        "HIL validation is valuable, but it is still insufficient for the overall conclusion in the article. The paper only presents a representative double lane transfer condition with a road adhesion coefficient of 0.4 and a target speed of 100 km/h. This is not sufficient to fully demonstrate the robustness and engineering applicability of the method.",
    )
    add_prose(
        doc,
        "[[B:Response-7:]] Thank you for this comment. We rebuilt the HIL platform around an NI PXIe-1071/PXIe-8135 real-time target, 500-kbps CAN bus, and NXP S32K144 MCU executing in real time at T_{c} = 10 ms in Section V-D, and complemented HIL validation with MTS damper bench characterization in Section V-A, variable-payload fishhook rollover prevention MIL tests in Section V-B, and variable-adhesion docking-road DLC MIL tests with online EKF friction estimation in Section V-C.",
    )
    add_prose(doc, "On Pages 11–12 (Section V-D and Table VII) of the revised manuscript, the real-time HIL comparison reads as follows:")
    add_quote_text(
        doc,
        "Because TTI-MPC intervenes ahead of yaw saturation while restraining steering growth via logarithmic weight scheduling, it trims e_{y,max} by 37.7%, e_{y,RMS} by 61.8%, and peak front-wheel angle by 48.6% relative to Static-MPC, while converging terminal error to 0.014 m, capping yaw rate at 10.71°/s, sustaining minimum speed at 85.81 km/h, and suppressing tail braking to 25.2 N·m.",
    )
    add_three_line_table(
        doc,
        "Table VII (Page 12): DLC90-μ0.40 Real-Time HIL Performance Summary",
        ["Controller", "e_{y,max} (m)", "e_{y,RMS} (m)", "δ_{max} (°)"],
        [
            ["Fixed-MPC", "4.328", "2.271", "38.55"],
            ["Static-MPC", "2.996", "1.442", "38.62"],
            ["TTI-MPC", "[[B:1.868]]", "[[B:0.552]]", "[[B:19.84]]"],
        ],
        [4.8, 3.8, 3.8, 3.6],
        blue_cols={1, 2, 3},
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-8.",
        "The paper compared uncontrolled, standard MPC, and the proposed PMPC. However, the standard MPC baseline description is not detailed enough, including its constraints, weights, available actuators, etc. The author should add ablation experiments, such as PMPC without priority scaling factor, PMPC without MR suspension contribution, PMPC without differential braking suppression, and fixed actuator priority scheme. Meanwhile, it is also necessary to compare with stronger recent integrated chassis control methods, such as robust MPC, nonlinear MPC, etc.",
    )
    add_prose(
        doc,
        "[[B:Response-8:]] Thank you for this recommendation. All baseline controllers are now strictly specified and matched in Table IV on Page 9: [[B:Fixed-MPC]] ablates risk scheduling with η ≡ 0, [[B:Static-MPC]] reproduces the analytical static-envelope risk scheduler of Zeng [[I:et al.]] [32], and [[B:TTI-MPC]] isolates the coupled yaw–roll TTI scheduler. We also added matched-budget CDC damper-model ablations comparing NFL-GRU against static NFL-MLP and NLCSNN [44] in Table III on Page 8, closed-loop feasible-region ablations comparing NFL-GRU against Static-LUT in Table V on Page 10, and dynamic LTR ablation with versus without M_{d}, yielding a 61.0% RMSE reduction on Pages 9–10. Direct closed-loop benchmarking against full nonlinear MPC, as discussed via Ricco [[I:et al.]] [19] in Section I, or robust MPC was not conducted under the single-core MCU budget and will be explored in future work.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-9.",
        "The real-time feasibility of the proposed MPC has not been fully demonstrated. The article states that the controller is deployed on the NI PXI real-time target machine with a sampling time of 10 ms, but does not report the QP solver, processor configuration, average and maximum solution times, or iteration times. As real-time implementation is one of the important advantages claimed by HIL experiments, these data should be provided.",
    )
    add_prose(
        doc,
        "[[B:Response-9:]] Thank you for this comment. Full hardware specifications, active-set QP solver statistics, cycle execution times, and memory footprints have been added on Pages 11–12 in Section V-D:",
    )
    add_quote_text(
        doc,
        "The bench pairs an NI PXIe-1071 chassis and NI PXIe-8135 real-time controller (running the 1-kHz CarSim and NFL-GRU plant) with an NXP S32K144 automotive MCU over an NI PXI-8513 500-kbps CAN bus at T_{c} = 10 ms. … Across the 12.42-s real-time run in Fig. 19, TTI-MPC averages 5.15 ms and peaks at 8.96 ms (7.13 ms at the 99th percentile), meeting the 10.0-ms deadline at every cycle with zero overruns. By engaging stabilizing authority gradually before constraints tighten, TTI-MPC also lowers average active-set QP iterations to 1.54 (solving in one iteration for 76.3% of steps), whereas Static-MPC suffers abrupt constraint activation and a 10.11-ms overrun at 9.15 s. The deployed firmware occupies 28.5% of Flash and 37.14 KB of 64 KB static SRAM on the S32K144 MCU.",
    )

    add_divider(doc)
    add_comment(
        doc,
        "Comment-10.",
        "The expression of the paper needs further refinement. Some of the figures are crowded and the legends are small, especially those related to actuators. The manuscript should check all formulas and tables for variables, subscripts, units, and symbol conventions. Meanwhile, the relationship between \"path tracking,\" \"lane keeping safety,\" and \"environmental constraints\" should also be described more consistently. In addition, English writing requires careful polishing to avoid excessive claims and enhance the clarity of technical expression.",
    )
    add_prose(
        doc,
        "[[B:Response-10:]] Thank you for these detailed suggestions. All 19 figures were regenerated at unified two-column dimensions with enlarged legible legends and separated state/actuator panels; all symbols, subscripts, and units across Tables I–VII and Eqs. (1)–(41) were audited for global consistency; quadratic path-tracking error in Eq. (31) and four-corner road-boundary safety in Eqs. (14) and (32d) were explicitly separated; and the English prose was polished throughout to remove overstated claims.",
    )

    add_divider(doc)
    add_prose(
        doc,
        "After an in-depth revision of the manuscript, we respectfully resubmit this work for your further consideration in [[I:IEEE Transactions on Vehicular Technology]].",
        before=6,
        after=8,
    )
    add_prose(doc, "Sincerely,", before=2, after=6)

    sig_tbl = doc.add_table(rows=1, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(sig_tbl, [8.2, 8.2])
    c_l, c_r = sig_tbl.rows[0].cells
    set_cell_borders(c_l)
    set_cell_borders(c_r)
    for c in (c_l, c_r):
        set_cell_margins(c, top=40, bottom=40, left=0, right=60)

    p_l = c_l.paragraphs[0]
    set_para_spacing(p_l, before=0, after=0, line=1.18)
    add_rich_runs(
        p_l,
        "[[B:Qiaobin Liu]] (Corresponding author)\nSouth China University of Technology\nGuangzhou 510640, China\nEmail: [[U:liuqiaobin@scut.edu.cn]]",
        size_pt=10.0,
    )
    p_r = c_r.paragraphs[0]
    set_para_spacing(p_r, before=0, after=0, line=1.18)
    add_rich_runs(
        p_r,
        "[[B:Chuan Hu]] (Co-corresponding author)\nSchool of Mechanical Engineering\nShanghai Jiao Tong University, Shanghai 200240, China\nEmail: [[U:chuan.hu@sjtu.edu.cn]]",
        size_pt=10.0,
    )

    doc.save(OUT_DOCX)
    print("EN_DOCX_WRITTEN_OK", OUT_DOCX, OUT_DOCX.stat().st_size)


if __name__ == "__main__":
    build()
