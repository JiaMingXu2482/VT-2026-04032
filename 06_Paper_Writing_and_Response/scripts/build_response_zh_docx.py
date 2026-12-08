import pathlib
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

OUT_DOCX = pathlib.Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\Letter_of_Response_VT-2026-04032_zh.docx"
)

REV_BLUE = RGBColor(0, 60, 180)
TEXT_BLACK = RGBColor(20, 20, 20)
COMMENT_GRAY = RGBColor(45, 45, 45)
BORDER_GRAY = "B0B8C4"
REV_HEX = "003CB4"
QUOTE_BG = "F5F8FF"


def set_run_font(run, size_pt=10.5, bold=False, italic=False, color=TEXT_BLACK, east_asia="宋体", ascii_font="Times New Roman"):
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
    rFonts.set(qn("w:eastAsia"), east_asia)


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
    """
    Recursive inline markup parser supporting nested:
      [[B:...]], [[I:...]], [[U:...]], [[BU:...]]
      ^{...}, _{...} (with balanced nested braces)
    """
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


def set_para_spacing(p, before=0, after=4, line=1.18, first_indent_cm=0.0, left_indent_cm=0.0):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if first_indent_cm:
        pf.first_line_indent = Cm(first_indent_cm)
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


def set_cell_margins(cell, top=55, bottom=55, left=100, right=100):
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
    set_para_spacing(p, before=6, after=6, line=1.18)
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
    set_para_spacing(p, before=before, after=after, line=1.18)
    add_rich_runs(p, text, base_color=color, size_pt=10.5)
    return p


def add_comment(doc, label, text):
    p = doc.add_paragraph()
    set_para_spacing(p, before=3, after=5, line=1.18)
    add_rich_runs(p, f"[[B:{label}]] [[I:{text}]]", base_color=COMMENT_GRAY, size_pt=10.2)
    return p


def add_quote_text(doc, text, after=3):
    p = doc.add_paragraph()
    set_para_spacing(p, before=2, after=after, line=1.16, left_indent_cm=0.55)
    set_para_border_shade(p, left_color=REV_HEX, left_sz="12", shade_fill=QUOTE_BG)
    add_rich_runs(p, text, base_color=REV_BLUE, size_pt=10.0)
    return p


def add_quote_bullet(doc, idx_str, title_str, body_str):
    p = doc.add_paragraph()
    set_para_spacing(p, before=1, after=3, line=1.16, left_indent_cm=0.85)
    set_para_border_shade(p, left_color=REV_HEX, left_sz="12", shade_fill=QUOTE_BG)
    add_rich_runs(p, f"{idx_str} [[I:{title_str}]] {body_str}", base_color=REV_BLUE, size_pt=10.0)
    return p


def add_quote_eq(doc, lines, eq_tag):
    """
    Render a blue manuscript equation row with borderless 2-col table:
    left cell = left blue border + shading + centered formula line(s),
    right cell = shading + right-aligned equation tag e.g. (21).
    """
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    row = tbl.rows[0]
    c_eq, c_tag = row.cells[0], row.cells[1]
    set_table_widths(tbl, [14.6, 1.8])

    # Shade both cells to match revquote block, left border only on c_eq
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
        set_para_spacing(p, before=1, after=1, line=1.15)
        add_rich_runs(p, line, base_color=REV_BLUE, size_pt=10.0)

    pt = c_tag.paragraphs[0]
    pt.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_para_spacing(pt, before=0, after=0, line=1.1)
    r_tag = pt.add_run(eq_tag)
    set_run_font(r_tag, size_pt=10.0, bold=False, color=REV_BLUE)

    # Small spacer after formula table
    sp = doc.add_paragraph()
    set_para_spacing(sp, before=0, after=2, line=0.6)


def add_three_line_table(doc, caption_text, headers, rows_data, col_widths_cm, blue_cols=None, bold_last_row=False):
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

    # Header row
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
        # Check optional horizontal midrule tuple support: if rdata starts with "---MID---"
        for j, val in enumerate(rdata):
            c = row_cells[j]
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(c, top=48, bottom=48, left=70, right=70)
            b_bot = ("single", 12, "000000") if is_last else None
            # Add subtle midrule above 150 kg and 200 kg in Table VI
            b_top = ("single", 4, "888888") if (caption_text.startswith("Table VI") and i in (3, 6)) else None
            set_cell_borders(c, top=b_top, bottom=b_bot)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            set_para_spacing(p, before=0, after=0, line=1.1)
            color = REV_BLUE if j in blue_cols else TEXT_BLACK
            is_bold_cell = val.startswith("[[B:") or (bold_last_row and is_last and j in blue_cols)
            if is_bold_cell and not val.startswith("[[B"):
                add_rich_runs(p, f"[[BU:{val}]]" if color == REV_BLUE else f"[[B:{val}]]", base_color=color, size_pt=9.5)
            else:
                add_rich_runs(p, val, base_color=color, size_pt=9.5)

    sp = doc.add_paragraph()
    set_para_spacing(sp, before=0, after=4, line=0.6)


def build():
    doc = Document()

    # A4 page setup
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.1)
    sec.bottom_margin = Cm(2.1)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    # Normal style defaults
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT_BLACK
    rPr = normal._element.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rFonts.set(qn("w:eastAsia"), "宋体")
    rPr.insert(0, rFonts)

    # Header Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p_title, before=0, after=8, line=1.2)
    r_t = p_title.add_run("审稿意见回复信（Letter of Response · 中文版）")
    set_run_font(r_t, size_pt=15, bold=True, color=TEXT_BLACK)
    r_t.underline = True

    # Metadata block
    meta_lines = [
        "[[B:稿件编号（Manuscript ID）：]]VT-2026-04032（重投）",
        "[[B:修改后标题（Revised Title）：]][[U:基于失稳时间风险调度的 AFS、DYC 和 SAS 协调控制（Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS）]]",
        "[[B:原标题（Original Title）：]][[I:基于优先级的多执行器车辆模型预测底盘协同控制（Priority-Based Coordinated Chassis Control for Multi-Actuator Vehicles via MPC）]]",
        "[[B:投稿期刊（Journal）：]][[I:IEEE Transactions on Vehicular Technology]]",
    ]
    for ml in meta_lines:
        p = doc.add_paragraph()
        set_para_spacing(p, before=0, after=2, line=1.15)
        add_rich_runs(p, ml, size_pt=10.2)

    add_prose(doc, "尊敬的吴晓东（Xiaodong Wu）副主编及各位审稿专家：", before=8, after=4)
    add_prose(
        doc,
        "衷心感谢副主编及各位审稿专家对前次投稿（[[B:VT-2026-04032]]）所提出的宝贵修改意见。这些专业且富有建设性的意见显著提升了本次重投稿件在控制机理与实验验证方面的严谨性与完整度。我们已按要求对全文进行了深度重构与修订，现稿为双栏 10-pt IEEE 格式共 [[B:14 页]]（满足 16 页篇幅上限）。为便于审阅，主要技术新增与修改内容在标蓝修改稿（[[I:main_TVT_TTI_Response.pdf]]）中以[[U:蓝色]]标出，并在下文中严格保留原稿章节、页码、公式编号与表格编号逐条摘录与作答。",
        before=2,
        after=6,
    )

    # =========================================================================
    # Section 1: AE
    # =========================================================================
    add_section_heading(doc, "1  致副主编（Associate Editor）回复")
    add_comment(
        doc,
        "副主编总评（Overall Comment）：",
        "经综合审稿专家意见，决定暂不录用本稿于 IEEE Transactions on Vehicular Technology。当前文稿所采用的控制架构仍属于传统分层底盘集成控制框架，所提方法相比现有技术的优势尚需进一步阐明；此外，实验验证部分的工况设计仍不够充分。但作者可根据审稿意见进行修改，并在 120 天内作为新稿重投。若选择重投，请在提交时注明原稿编号（VT-2026-04032），并附上一份详尽的修改说明以逐项回应副主编及审稿专家意见。重投文稿将进入新一轮审稿流程，请注意最终 IEEE 双栏排版的正文、图表、参考文献及作者简介正文字体不得小于 10 pt，常规论文总页数不超过 16 页。",
    )
    add_prose(
        doc,
        "[[B:回复（Response）：]]感谢副主编给予坦诚中肯的批评以及注明 [[B:VT-2026-04032]] 重新投稿的机会。针对传统分层集成底盘控制架构的不足，我们重构了核心控制机理——以耦合横摆–侧倾失稳时间 TTI 风险权重调度替代经验式优先级缩放，并考虑 SAS 系统的动态耗散特性与迟滞约束，通过在线 NFL-GRU 减振器模型实时提供可达阻尼力边界以替代静态悬架边界；并将第 V 节（Section V）扩充为四项并行的实验与仿真验证活动：(A) CDC 减振器正模型和逆模型建模验证；(B) 车速 60 km/h 下的鱼钩 MIL 工况；(C) 车速 80 km/h 下附着系数由 0.85 降为 0.40 的对接路面 DLC MIL 工况；(D) 车速 90 km/h 下 μ = 0.40 的低附着 DLC HIL 工况。",
    )
    add_prose(doc, "修改稿第 2 页（Section I）将全文三项主要贡献凝练如下：")
    add_quote_bullet(
        doc,
        "1.",
        "NFL-GRU 减振器模型与上下层一致的抗侧翻可行性：",
        "将唯象非线性特征基函数与双层 GRU 隐状态记忆相结合，通过在线端点电流前推滚动向控制上下层实时提供考虑迟滞特性的动态阻尼力边界，并保证下层分配电流始终处于动态耗散可行域内。",
    )
    add_quote_bullet(
        doc,
        "2.",
        "方向感知耦合横摆–侧倾 TTI 指标：",
        "基于非线性横摆–侧倾前推积分检测离散首次越界时刻，经线性饱和映射与对称低通滤波生成调度因子，有效避免域内急剧失稳漏判。",
    )
    add_quote_bullet(
        doc,
        "3.",
        "TTI 风险调度的多执行器底盘集成控制框架：",
        "将在线 CDC 耗散可行域嵌入集成 MPC 上层约束，并结合对数律 AFS/DYC 风险权重调度与四轮最优化分配，显著提升跟踪精度、侧翻安全裕度及制动平顺性。",
    )

    add_prose(doc, "修改稿第 5 页和第 7 页（Sections III-B 与 III-D）给出了区别于传统分层控制框架的两项核心数学表述：")
    add_quote_eq(
        doc,
        [
            "F_{dij}^{l}(k) = min{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },   F_{dij}^{u}(k) = max{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) }",
            "F_{dij}^{l}(k) ≤ F_{dij}(k) ≤ F_{dij}^{u}(k)",
        ],
        "(21)",
    )
    add_quote_eq(
        doc,
        [
            "M_{d}^{max}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{u}(k) − F_{dil}^{l}(k)),   M_{d}^{min}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{l}(k) − F_{dil}^{u}(k))",
        ],
        "(22)",
    )
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} · 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} · 10^{−η(k)}",
        ],
        "(34)",
    )

    # =========================================================================
    # Section 2: Reviewer #1
    # =========================================================================
    add_section_heading(doc, "2  致审稿人 #1（Reviewer #1）回复", page_break=True)
    add_prose(
        doc,
        "[[B:回复综述：]]感谢审稿人 #1 极具建设性的审稿意见，使我们在基线控制器严格对齐、嵌入式实机耗时统计、载荷与附着系数变化验证、动态 LTR 建模以及权重调度方法论方面获得了实质性提升。",
    )

    # R1 C1
    add_divider(doc)
    add_comment(
        doc,
        "Comment-1（审稿人意见 1）：",
        "本文把所提基于优先级的 MPC（PMPC）与“Standard MPC”进行了对比，但未详细交待该标准 MPC 的具体配置，包括权重矩阵和约束如何设置，以及其目标函数是否与去掉优先级缩放因子 (γ) 后完全一致。予以澄清将使对比更具说服力。",
    )
    add_prose(
        doc,
        "[[B:Response-1（回复 1）：]]感谢指正这一配置描述遗漏。我们在修改稿中用严格对齐的三组控制器替代了原描述不清的基线——[[B:Fixed-MPC]]、改编自 Zeng 等人 [32] 的 [[B:Static-MPC]]，以及 [[B:TTI-MPC]]。三者共用完全一致的预测模型、约束条件、权重矩阵和下层分配器，仅隔离风险调度因子 η。",
    )
    add_prose(doc, "修改稿第 6 页（Section III-C）和第 9 页（Section V-B 及 Table IV）给出了三组基线定义与完整参数表：")
    add_quote_eq(
        doc,
        ["ρ_{0} = max{ |r| / r_{lim}, |α_{r}| / α_{r,lim}, |LTR_{meas}| / 0.80 }"],
        "(29)",
    )
    add_quote_eq(
        doc,
        ["η_{stat,raw} = sat_{[0,1]}( (ρ_{0} − 0.70) / 0.30 )"],
        "(30)",
    )
    add_quote_text(
        doc,
        "在 CarSim–Simulink 模型在环（MIL）仿真中，三种控制器采用完全相同的车辆参数、执行器物理限值与松弛尺度（Table IV）：Fixed-MPC 固定 η_{fixed} ≡ 0；Static-MPC 采用式 (29)–(30) 与实测 LTR 计算 η_{stat,raw}；TTI-MPC 通过 Algorithm 1 计算 η_{TTI,raw}。Static-MPC 与 TTI-MPC 共用同一个 30-ms 对称低通滤波器 (28)，在后续所有闭环工况中仅隔离风险指标本身。",
    )
    add_three_line_table(
        doc,
        "Table IV（第 9 页）：典型控制器配置参数",
        ["参数 (Parameter)", "FishHook60", "Dock80 / DLC90-μ0.40"],
        [
            ["T_{s} / T_{c} (s)", "0.05 / 0.01", "0.10 / 0.01"],
            ["N_{p} / N_{c}", "12 / 6", "10 / 5"],
            ["[[B:Q]]_{norm}", "[0, 10, 40, 0, 0, 0]", "[0, 0, 10, 0, 50, 20]"],
            ["[[B:R]]_{norm}", "[0.1, 500, 50]", "[100, 200, 0.1]"],
            ["[[B:w]]_{slack}", "[100, 100, 10000, 0.001]", "[2000, 2000, 2000, 2000]"],
            ["μ", "0.90", "0.85 → 0.40 / 0.40"],
        ],
        [4.6, 5.2, 6.2],
        blue_cols={1, 2},
    )

    # R1 C2
    add_divider(doc)
    add_comment(
        doc,
        "Comment-2（审稿人意见 2）：",
        "所提方法采用了带软约束二次规划（QP）求解器的分层 MPC 框架，控制周期 t_{s} = 10 ms。虽然在 NI PXI 上开展了 HIL 测试，但文稿缺少计算负担的定量指标。请补充每个控制周期的平均及最大执行时间以显式证明其实时可行性。",
    )
    add_prose(
        doc,
        "[[B:Response-2（回复 2）：]]感谢建议。我们已将完整控制算法部署至 NXP S32K144 微控制器，通过 500-kbps CAN 总线与 NI PXIe-1071/PXIe-8135 实时目标机在 T_{c} = 10 ms 周期下闭环运行，并在文中补充了单步计算耗时、QP 迭代次数分布及 MCU 内存占用。",
    )
    add_prose(doc, "修改稿第 11–12 页（Section V-D）的 HIL 实时算力测试结果如下：")
    add_quote_text(
        doc,
        "实验台架由 NI PXIe-1071 机箱与 NI PXIe-8135 实时控制器（以 1 kHz 运行 CarSim 与 NFL-GRU 被控对象）和 NXP S32K144 车规级 MCU 通过 NI PXI-8513 500-kbps CAN 总线在 T_{c} = 10 ms 下对接构成。… 在 Fig. 19 所示 12.42-s 实时运行全程中，TTI-MPC 平均耗时 5.15 ms，峰值 8.96 ms（99 分位 7.13 ms），每一周期均满足 10.0-ms 截止时间且零超时。由于在约束收紧前逐步释放稳定控制权，TTI-MPC 将有效集 QP 平均迭代次数降至 1.54 次（76.3% 的步长在 1 次迭代内收敛）；相比之下，Static-MPC 因约束突兀激活而在 9.15 s 处出现 10.11-ms 超时。所部署固件占用 S32K144 MCU 28.5% Flash 与 37.14 KB（共 64 KB）静态 SRAM。",
    )

    # R1 C3
    add_divider(doc)
    add_comment(
        doc,
        "Comment-3（审稿人意见 3）：",
        "车辆动力学模型采用了固定参数（例如总质量 m = 1860 kg、质心高度 h_{g} = 0.671 m）。实际工况中乘员及货物载荷会显著改变这些参数，从而直接影响侧翻指标（LTR）与稳定裕度。请补充参数不确定性下 PMPC 性能的讨论或简要敏感性分析。",
    )
    add_prose(
        doc,
        "[[B:Response-3（回复 3）：]]感谢提出这一工程实际问题。我们将第 2 页 Table I 中的所有标称参数更新为与 CarSim 测试车辆严格一致，其中总质量 m = 1830 kg、质心高度 h_{g} = 0.676 m，并在第 V-B 节鱼钩工况中补充了控制器参数保持固定不变时未建模的 [[B:100、150 与 200 kg]] 顶置载荷鲁棒性评估。",
    )
    add_prose(doc, "修改稿第 9–10 页（Section V-B 及 Table VI）的变载荷敏感性结果如下：")
    add_quote_text(
        doc,
        "在不重新整定任何控制器参数的情况下，进一步开展了 100 kg 与 200 kg 顶置载荷测试，结果汇总于 Table VI。在所有测试载荷下，TTI-MPC 均取得最小的峰值侧倾角，并在 200 kg 载荷下将超过防侧翻阈值的累计超限时间相比 Static-MPC 削减 62.5%，相比 Fixed-MPC 削减 89.7%。",
    )
    add_three_line_table(
        doc,
        "Table VI（第 10 页）：FishHook60 变载荷防侧翻性能汇总（0–8 s）",
        ["顶置载荷 (Roof Load)", "控制器 (Controller)", "φ_{max} (°)", "T_{LTR≥0.80} (s)"],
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
        [3.8, 4.4, 3.8, 4.0],
        blue_cols={2, 3},
    )

    # R1 C4
    add_divider(doc)
    add_comment(
        doc,
        "Comment-4（审稿人意见 4）：",
        "HIL 验证仅在均匀低附着路面（μ = 0.4）开展，极限工况常涉及变附着或对开路面（split-μ）。若路面附着系数动态变化，控制器如何自适应？探讨对附着系数的依赖及变 μ 性能将显著增强本文说服力；同时应补充更多工况以进一步支撑控制器的优越性与鲁棒性。",
    )
    add_prose(
        doc,
        "[[B:Response-4（回复 4）：]]感谢建议。我们在控制器中集成了在线 EKF 路面附着系数估计器，并在鱼钩工况与低附着 DLC HIL 工况之外新增了对接路面 DLC MIL 工况。对开路面实验尚未纳入当前验证集，已规划在第 VI 节第 13 页的未来实车试验场测试中开展。",
    )
    add_prose(doc, "修改稿第 4、6–7 与 10–11 页（Sections III-A、III-C、IV-B 与 V-C）给出了附着自适应约束与对接路面结果：")
    add_quote_eq(
        doc,
        [
            "|r| ≤ r_{max},     |(v_{y} − l_{r}r) / v_{x}| ≤ α_{r,max}",
            "r_{max} = μg / v_{x},     α_{r,max} = arctan( 3μF_{zr} / |C_{αr}| )",
        ],
        "(11)",
    )
    add_quote_eq(
        doc,
        ["F_{xij}^{u} = min{ T_{bij}^{max} / R_{e},  F_{xij}^{ell} }"],
        "(18)",
    )
    add_quote_eq(
        doc,
        ["r_{lim} = 0.85 (μg / v_{x}),     α_{r,lim} = 0.85 arctan( 3μF_{zr} / |C_{αr}| )"],
        "(24)",
    )
    add_quote_eq(
        doc,
        ["Γ_{b} = (R_{e}μ)^{−2} diag( F_{z,fl}^{−2}, F_{z,rl}^{−2}, F_{z,fr}^{−2}, F_{z,rr}^{−2} )"],
        "(37)",
    )
    add_quote_text(
        doc,
        "[[B:Section V-C（第 10–11 页）：]]在线扩展卡尔曼滤波器（EKF）对所有控制器实时估计路面附着系数 μ̂（不引入人为滤波延迟）。如 Fig. 14 所示，μ̂ 在直线段稳定无漂移，且当 X = 80 m 后横向激励建立时迅速收敛至真实低附着水平。… 依托无辅助横摆–侧倾前推积分预判轨迹发散，TTI-MPC 在轮胎饱和前主动激活 η_{TTI}，通过增大 R_{Δδ} 抑制过度转向并平顺释放 DYC 横摆稳定力矩；当回正行程向安全域内收敛后，η_{TTI} 在 Fig. 16(c) 中迅速回落归零。由此，TTI-MPC 将横向 RMS 误差相比 Static-MPC 降低 19.4%、相比 Fixed-MPC 降低 59.3%，峰值前轮转角和峰值制动横摆力矩分别比 Static-MPC 减小 31.4% 与 17.2%，并彻底消除了尾部拖刹现象。",
    )

    # R1 C5
    add_divider(doc)
    add_comment(
        doc,
        "Comment-5（审稿人意见 5）：",
        "公式 (23) 中的预测横向载荷转移率（LTR）建立在准静态侧倾动力学假设之上。鉴于双移线属于强瞬态剧烈工况，请论证为何准静态假设足够适用，并讨论忽略瞬态侧倾阻尼力是否会低估侧翻风险。",
    )
    add_prose(
        doc,
        "[[B:Response-5（回复 5）：]]感谢建议。我们已将原准静态公式升级为同时包含 (mh_{g} − m_{s}h_{s})a_{y} 与瞬态阻尼力矩 M_{d} 的动态 LTR 表达式，并与高保真 CarSim 真值进行了直接对比验证。",
    )
    add_prose(doc, "修改稿第 4、6 与 9–10 页（Sections III-A、III-C 与 V-B）给出的动态 LTR 表达式与对比结果如下：")
    add_quote_eq(
        doc,
        ["LTR_{p} = (2 / (mgt_{w})) · [ (mh_{g} − m_{s}h_{s})a_{y} + K_{t}φ + M_{d} ]"],
        "(12)",
    )
    add_quote_eq(
        doc,
        ["|LTR_{p}(k)| ≤ LTR_{m}"],
        "(13)",
    )
    add_quote_text(
        doc,
        "[[B:Section III-C（第 6 页）：]]对于侧倾通道，沿着无辅助轨迹在 M_{d} = 0 下计算式 (12) 得到动态载荷转移率 LTR 与归一化判据 ρ_{roll} = |LTR| / LTR_{m}。",
    )
    add_quote_text(
        doc,
        "[[B:Section V-B（第 9–10 页）：]]由于式 (12) 直接计及抗侧倾阻尼力矩 M_{d} 与侧向加速度动态而非仅依赖准静态侧倾角，LTR_{p} 与 CarSim 真值高度吻合（R^{2} = 0.9933），并在 |LTR| = 0.65 处提供清晰的超前预警，预测误差相比忽略 M_{d} 减小 61.0%，相比准静态估计减小 82.9%。",
    )

    # R1 C6
    add_divider(doc)
    add_comment(
        doc,
        "Comment-6（审稿人意见 6）：",
        "本文采用了带摩擦椭圆修正因子的 Fiala 轮胎模型来表征纵横向耦合力。尽管计算高效，该模型在重度制动与大转角急转复合滑移极限区间的精度低于魔术公式（Pacejka Magic Formula）。请评论强制动急转联合工况下该轮胎模型的保真度。",
    )
    add_prose(
        doc,
        "[[B:Response-6（回复 6）：]]感谢宝贵意见。在所有 MIL 与 HIL 仿真中，被控对象均运行 CarSim 高保真经验复合滑移轮胎模型；而嵌入式控制器采用解析 Fiala 模型执行切线重新线性化，并结合式 (18) 的每轮摩擦椭圆极限约束以及式 (24) 的 0.85 横摆安全包络收缩因子留出临界饱和裕度。",
    )
    add_prose(doc, "修改稿第 3–4 与第 6 页（Sections II-A2、II-B、III-A 与 III-C）中相关公式表述如下：")
    add_quote_eq(
        doc,
        [
            "F_{y} = −C_{α}z + (C_{α}^{2}/(3μF_{z}))|z|z − (C_{α}^{3}/(27(μF_{z})^{2}))z^{3},   |α| ≤ α_{sl}",
            "F_{y} = −μF_{z} sgn(α),   其余情况",
        ],
        "(5)",
    )
    add_quote_eq(
        doc,
        ["F_{xij}^{u} = min{ T_{bij}^{max} / R_{e},  F_{xij}^{ell} }"],
        "(18)",
    )
    add_quote_text(
        doc,
        "其中 F_{xij}^{ell} = √( max{0, (μF_{zij})^{2} − F_{yij}^{2}} ) 为摩擦椭圆纵向力储备。在当前工作点对式 (5) 切线线性化可得 F_{yi} ≈ C̄_{i}α_{i} + F_{yi}^{0}。对于 [TTI 前推积分中的] 横摆通道，理论包络乘以 0.85 收缩系数以保留临界饱和安全裕度：",
    )
    add_quote_eq(
        doc,
        ["r_{lim} = 0.85 (μg / v_{x}),     α_{r,lim} = 0.85 arctan( 3μF_{zr} / |C_{αr}| )"],
        "(24)",
    )

    # R1 C7
    add_divider(doc)
    add_comment(
        doc,
        "Comment-7（审稿人意见 7）：",
        "Table 3 列出了 MPC 的全部参数（含权重矩阵 Q, R, W_{ε}, W_{γ}）。其中优先级缩放因子惩罚权重 W_{γ,DB} 与 W_{γ,MR} 跨越多个数量级。请简要说明权重整定方法：是依赖试凑调参，还是存在确保执行器预期层级关系的系统性整定准则？",
    )
    add_prose(
        doc,
        "[[B:Response-7（回复 7）：]]我们同意原跨越多个数量级的 W_{γ} 惩罚权重确实依赖手工调参。本次修订中已彻底移除缩放变量 [[B:γ]] 与权重 W_{γ}，在 Table IV 中依据各物理通道尺度统一归一化状态、控制与松弛权重；同时基于 0.20-s 制动建立滞后 [33] 与车身侧倾四分之一周期物理确定 TTI 预警触发阈值 T_{th} = 0.40 s 并辅以 30-ms 对称低通滤波，进而通过式 (34) 在线调度 AFS 与 DYC 增量权重。",
    )
    add_prose(doc, "修改稿第 6–7 页（Sections III-C 与 III-D）中该系统化调度律如下：")
    add_quote_eq(
        doc,
        ["η_{raw}(TTI) = sat_{[0,1]}( (T_{th} − TTI) / (T_{th} − T_{min}) )"],
        "(27)",
    )
    add_quote_text(
        doc,
        "其中 T_{min} = 0.10 s 定义满干预上限，T_{th} = 0.40 s 依据 0.20-s 制动响应滞后 [33] 及车身侧倾四分之一周期物理确定。鉴于式 (26) 离散前推穿越时刻以 Δt = 0.01 s 为步长跳变，在 T_{c} = 0.01 s 控制频率下对 TTI 调度器与静态包络基线施加完全相同的 30-ms 对称一阶低通滤波：",
    )
    add_quote_eq(
        doc,
        ["η(k) = a_{lpf}η(k−1) + (1 − a_{lpf})η_{raw}(k)"],
        "(28)",
    )
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} · 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} · 10^{−η(k)}",
        ],
        "(34)",
    )
    add_quote_text(
        doc,
        "当 η → 0 时，两项权重保持标称基线值，优先发挥 AFS 路径跟踪并抑制不必要制动；当 η → 1 时，R_{M_{z}} 降低一个数量级以释放 DYC 横摆/侧倾稳定权限，同时 R_{Δδ} 增大一个数量级以约束接近路面附着极限时的前轮过度转向，且其余状态权重与安全约束全程保持不变。",
    )

    # =========================================================================
    # Section 3: Reviewer #2
    # =========================================================================
    add_section_heading(doc, "3  致审稿人 #2（Reviewer #2）回复", page_break=True)
    add_comment(
        doc,
        "审稿人 #2 总评：",
        "本文提出了一种分层 MPC 框架以协调安全边界与路径跟踪性能之间的冲突。该研究主题具有一定吸引力，但在工程实用性与技术细节澄清方面仍有若干问题需要解决，以提升论文质量与清晰度。",
    )
    add_prose(doc, "[[B:回复综述：]]感谢审稿人 #2 对本文研究思路的肯定及提出的工程实用性问题。我们已逐条正面回应如下。")

    # R2 C1
    add_divider(doc)
    add_comment(
        doc,
        "Comment-1（审稿人意见 1）：",
        "所提 PMPC 框架假设公式 (16) 状态空间模型所需的全部车辆状态（包括质心侧偏角、侧倾角及轮胎力）均可直接获得。实际工程中侧偏角与轮胎力测量成本高且难以直测，需依赖状态估计器或观测器。请讨论控制器对状态估计误差、相位滞后及传感器噪声的鲁棒性；若能补充注入测量噪声的仿真算例将显著提升工程实用性。",
    )
    add_prose(
        doc,
        "[[B:Response-1（回复 1）：]]感谢提出这一工程关键问题。目前，前后轴侧向轮胎力已改为在控制器内部由第 3 页第 II-B 节的切线线性化 Fiala 模型实时解析求取，无需依赖昂贵的六分力轮胎力传感器；针对动态估计收敛过程与通信滞后的鲁棒性，已在第 V-C 节对接路面 DLC 在线 EKF 附着估计及第 V-D 节 Controller-HIL 10-ms CAN 链路实时闭环中得到检验。需要如实说明的是，本文尚未开展联合随机测量噪声注入与全状态侧偏/侧倾观测器的专项仿真验证，该工作已列入第 13 页第 VI 节实车试验场研究计划中。",
    )
    add_prose(doc, "修改稿第 10–11 页与第 13 页（Sections V-C 与 VI）的相关表述如下：")
    add_quote_text(
        doc,
        "[[B:Section V-C（第 10–11 页）：]]在线扩展卡尔曼滤波器（EKF）对所有控制器实时估计路面附着系数 μ̂（不引入人为滤波延迟）。如 Fig. 14 所示，μ̂ 在直线段稳定无漂移，且当 X = 80 m 后横向激励建立时迅速收敛至真实低附着水平。",
    )
    add_quote_text(
        doc,
        "[[B:Section VI（第 13 页）：]]未来工作将重点推进实车试验场测试以及模型失配条件下的形式化闭环稳定性分析。",
    )

    # R2 C2
    add_divider(doc)
    add_comment(
        doc,
        "Comment-2（审稿人意见 2）：",
        "公式 (35) 考虑了转向、制动和悬架系统的最大执行速率约束，但文稿似乎未显式建模不同异构执行器固有的纯时间滞后（如液压差动制动相比 AFS 或磁流变减振器具有更大延迟）。MPC 预测模型如何考虑这些差异化执行器延迟？在高频紧急避障中忽略延迟是否会造成相位裕度降低或失稳？",
    )
    add_prose(
        doc,
        "[[B:Response-2（回复 2）：]]感谢提出这一重要问题。对于减振器，阀芯压力建立滞后与迟滞特性已通过 10-ms NFL-GRU 隐状态前推滚动直接隐含于实时可行域 Ω_{k} 中；对于制动建压滞后，我们通过将 TTI 预警触发阈值 T_{th} = 0.40 s 物理锚定于名义 0.20-s 制动建压滞后 [33] 实现超前预留，同时利用速率约束式 (15) 抑制控制增量突变。在当前虚拟化执行器 HIL 台架中尚未显式加入液压纯延时模块，实车液压纯延迟特性补偿将在第 13 页第 VI 节所述的未来实车试验场测试中进一步验证。",
    )
    add_prose(doc, "修改稿第 4–6 页（Sections III-A、III-B 与 III-C）的相关机制表述如下：")
    add_quote_eq(
        doc,
        ["|Δ[[B:u]](k)| ≤ Δ[[B:u]]_{max},     Δ[[B:u]]_{max} = T_{c} [ Δδ̇_{max},  Ṁ_{z,max},  Ṁ_{d,max} ]^{T}"],
        "(15)",
    )
    add_quote_text(
        doc,
        "[[B:Section III-B（第 5 页）：]]由于在线 NFL-GRU 前推滚动已将迟滞、建压动态及阀响应可行性直接内嵌于可行区间 Ω_{k}，上层预测模型不再需要额外的抗侧倾一阶滞后状态变量。",
    )
    add_quote_text(
        doc,
        "[[B:Section III-C（第 6–7 页）：]]",
    )
    add_quote_eq(
        doc,
        ["η_{raw}(TTI) = sat_{[0,1]}( (T_{th} − TTI) / (T_{th} − T_{min}) )"],
        "(27)",
    )
    add_quote_text(
        doc,
        "其中 T_{min} = 0.10 s 定义满干预上限，T_{th} = 0.40 s 依据 0.20-s 制动响应滞后 [33] 与车身侧倾四分之一周期确定。… 如 Fig. 4(b) 所示，在直行起手半正弦脉冲转向激励下，η_{TTI} 相比 η_{stat} 提前 0.07 s 上升以预留制动建压时间，并在车体回正恢复后提前 0.04 s 释放，消除了回正段的误制动拖滞。",
    )

    # R2 C3
    add_divider(doc)
    add_comment(
        doc,
        "Comment-3（审稿人意见 3）：",
        "所提策略重度依赖半主动悬架产生抗侧倾力矩以调节垂向载荷转移并拓展稳定域。然而商用车 SAS 的主要功能通常是隔振以保障乘坐舒适性。请评价 PMPC 干预期间侧翻安全性与乘坐舒适性（如簧上质量垂向加速度、悬架动行程）之间的权衡关系：在优先保证稳定性时是否会导致舒适性严重恶化？抑或鉴于极限工况历时短暂该影响可以忽略？",
    )
    add_prose(
        doc,
        "[[B:Response-3（回复 3）：]]感谢提出这一权衡问题。本文研究对象为短时紧急极限避险与防侧翻工况，此时防侧翻与横摆失稳安全优先级高于垂向舒适性隔振；同时，我们在下层悬架分配目标函数中引入式 (38) 的阻尼增量平滑项，取 ρ_{c} = 0.05，配合 NFL-GRU 迟滞感知可达边界使阀控电流变化率在 Table V 中降低 58.4%，从而避免了传统方案的阀芯高频抖振与冲击。垂向路面不平度激励及垂向/俯仰舒适性指标在当前第 2 页第 II-A 节的 3-DOF 横摆–侧倾极限建模范围内予以忽略。",
    )
    add_prose(doc, "修改稿第 1、2、8 与 10 页（Sections I、II-A、IV-C 与 Table V）的相关内容与统计结果如下：")
    add_quote_text(
        doc,
        "[[B:Section I（第 1 页）：]]Zhang 等人 [18] 将速度相关的半主动边界嵌入自适应 MPC 以提升垂向舒适性，但未涉及与 AFS 及 DYC 协同的耦合横摆–侧倾极限稳定控制。",
    )
    add_quote_text(
        doc,
        "[[B:Section II-A（第 2 页）：]]模型忽略非簧载质量侧倾惯量、横风扰动以及垂向/俯仰对侧偏刚度的耦合效应；路径跟踪误差动力学采用小航向角偏差假设。",
    )
    add_quote_eq(
        doc,
        [
            "min_{[[B:u]]_{CDC}}  J_{CDC} = ‖ [[B:B]]_{c}[[B:u]]_{CDC} − M_{d}^{ref} ‖^{2} + ρ_{d} [[B:u]]_{CDC}^{T} [[B:Γ]]_{d} [[B:u]]_{CDC} + ρ_{c} ‖ [[B:u]]_{CDC} − [[B:u]]_{CDC}^{−} ‖^{2}"
        ],
        "(38)",
    )
    add_quote_text(
        doc,
        "[[B:Section V-B（第 10 页）：]]通过依据实时 GRU 隐状态在线更新 Ω_{k}，NFL-GRU 彻底消除了上层指令越界，大幅削减了闭环力矩与单角阻尼力跟踪误差，并将电流变化率降低 58.4%，避免了高频开关震荡。",
    )
    add_three_line_table(
        doc,
        "Table V（第 10 页）：FishHook60-c150 下 CDC 可行域对比消融实验",
        ["评估指标 (Metric)", "Static-LUT", "NFL-GRU (本文方法)"],
        [
            ["M_{d}^{ref} 越界 > 10 N·m 占比 (%)", "60.25", "[[B:0.00]]"],
            ["闭环 M_{d} 跟踪 RMSE (N·m)", "149.2", "[[B:59.8]]"],
            ["四角阻尼力 F_{d} RMSE (N)", "122.7", "[[B:49.9]]"],
            ["控制电流变化率 RMS(ΔI) (A)", "0.507", "[[B:0.211]]"],
        ],
        [6.8, 4.4, 4.8],
        blue_cols={1, 2},
    )

    # R2 C4
    add_divider(doc)
    add_comment(
        doc,
        "Comment-4（审稿人意见 4）：",
        "在分层控制架构中，上层 MPC 计算广义虚拟控制指令，随后由下层 QP 进行分配。由于下层 QP 同样施加了严格的物理约束（如摩擦圆约束），存在下层无法完全实现上层指令的风险。框架如何处理潜在的指令截断？当下游执行器饱和时，是否存在反馈机制通知上层 MPC？",
    )
    add_prose(
        doc,
        "[[B:Response-4（回复 4）：]]感谢关注这一上下层架构一致性关键问题。上层 MPC 在处理 M_{z} 约束时已内置实时反馈机制，即在每个控制步长根据当前车轮垂向载荷、侧向轮胎力与前轮转角经式 (18)–(20) 实时更新融合摩擦椭圆的制动横摆力矩上下界 M_{z}^{min} 与 M_{z}^{max}；并与式 (16) 的 AFS 转向幅值包络 Δδ^{min} 与 Δδ^{max} 以及式 (21)–(22) 的在线 10-ms NFL-GRU 实时可达抗侧倾力矩区间 Ω_{k} = [M_{d}^{min}(k), M_{d}^{max}(k)] 一同直接嵌入上层 MPC 盒式约束式 (33) 中，同时下层悬架逆映射式 (40) 严格在同一对端点之间做线性插值，从结构上实现上下层可行域一一对齐。",
    )
    add_prose(doc, "修改稿第 4–5 与第 7–8 页（Sections III-A、III-B、III-D 与 IV-C）中的一致性约束与逆映射公式如下：")
    add_quote_eq(
        doc,
        ["Δδ^{min} = max{ −Δδ_{lim},  δ_{min} − δ_{d} },     Δδ^{max} = min{ Δδ_{lim},  δ_{max} − δ_{d} }"],
        "(16)",
    )
    add_quote_eq(
        doc,
        ["[[B:b]] = [ b_{fl}, b_{rl}, b_{fr}, b_{rr} ] = [ (t_{w}/2)cosδ − l_{f}sinδ,  t_{w}/2,  −(t_{w}/2)cosδ − l_{f}sinδ,  −t_{w}/2 ]"],
        "(19)",
    )
    add_quote_eq(
        doc,
        ["M_{z}^{min} = ∑_{ij} min(0, b_{ij})F_{xij}^{u},     M_{z}^{max} = ∑_{ij} max(0, b_{ij})F_{xij}^{u}"],
        "(20)",
    )
    add_quote_eq(
        doc,
        [
            "F_{dij}^{l}(k) = min{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) },   F_{dij}^{u}(k) = max{ F_{ij}^{I_{min}}(k), F_{ij}^{I_{max}}(k) }",
            "F_{dij}^{l}(k) ≤ F_{dij}(k) ≤ F_{dij}^{u}(k)",
        ],
        "(21)",
    )
    add_quote_eq(
        doc,
        ["M_{d}^{max}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{u}(k) − F_{dil}^{l}(k)),   M_{d}^{min}(k) = ∑_{i∈{f,r}} (d_{i}/2)(F_{dir}^{l}(k) − F_{dil}^{u}(k))"],
        "(22)",
    )
    add_quote_eq(
        doc,
        ["[[B:u]]_{min}(k) = [ Δδ^{min},  M_{z}^{min},  M_{d}^{min}(k) ]^{T},     [[B:u]]_{max}(k) = [ Δδ^{max},  M_{z}^{max},  M_{d}^{max}(k) ]^{T}"],
        "(33)",
    )
    add_quote_eq(
        doc,
        ["I_{ij}(k) = I_{min} + (I_{max} − I_{min}) sat_{[0,1]}( λ_{ij}(k) ),     λ_{ij}(k) = (F_{des,ij}(k) − F_{ij}^{I_{min}}(k)) / (F_{ij}^{I_{max}}(k) − F_{ij}^{I_{min}}(k))"],
        "(40)",
    )
    add_prose(
        doc,
        "台架测试验证了第 9 页端点逆映射全验证窗 R^{2} = 0.9969、活跃切换段 R^{2} = 0.9932；闭环鱼钩工况测试实现了 0.00% 上层越界率，相比第 10 页 Table V 中 Static-LUT 的 60.25% 越界率形成鲜明对比。",
    )

    # R2 C5
    add_divider(doc)
    add_comment(
        doc,
        "Comment-5（审稿人意见 5）：",
        "第 III-A 节对连续系统采用一阶保持（FOH）离散化得到方程 (17)。在常规数字控制实现中，由于 ECU 在采样间隔内输出阶跃恒定控制量，通常假设零阶保持（ZOH）。请澄清此处选用 FOH 而非 ZOH 的依据：物理硬件是否真在步间线性插值，还是出于提高预测精度的数学选择？",
    )
    add_prose(
        doc,
        "[[B:Response-5（回复 5）：]]感谢指正这一硬件与模型离散化不匹配问题。由于微控制器确以每个控制周期向 CAN 总线更新分段常值控制指令，我们已将原一阶保持全面替换为标准零阶保持离散化。",
    )
    add_prose(doc, "修改稿第 3 页（Section III-A）给出的增广预测模型表述如下：")
    add_quote_text(
        doc,
        "连续模型 (8) 在预测步长 T_{s} 下经零阶保持（ZOH）离散化得到 ([[B:A]]_{d}, [[B:B]]_{d}, [[B:D]]_{d})，同时控制输入以控制周期 T_{c} = 0.01 s 刷新。定义增广状态 [[B:ζ]](k) = [ [[B:ξ]]^{T}(k), [[B:u]]^{T}(k−1) ]^{T} ∈ ℝ^{9} 与控制增量 Δ[[B:u]](k) = [[B:u]](k) − [[B:u]](k−1)，可得：",
    )
    add_quote_eq(
        doc,
        ["[[B:ζ]](k+1) = Ã [[B:ζ]](k) + B̃ Δ[[B:u]](k) + D̃ [[B:w]](k)"],
        "(10)",
    )

    # R2 C6
    add_divider(doc)
    add_comment(
        doc,
        "Comment-6（审稿人意见 6）：",
        "应补充更多驾驶工况以进一步验证动态性能，仅单一高速双移线测试不足以全面证明。",
    )
    add_prose(
        doc,
        "[[B:Response-6（回复 6）：]]感谢建议。修改稿第 8–12 页第 V 节现已涵盖四项独立验证试验：第 V-A 节与 Table III 的 CDC 减振器台架建模及端点逆映射验证；第 V-B 节与 Tables V–VI 的变载荷鱼钩防侧翻 MIL 与静态可行域消融测试；第 V-C 节路面附着突变下附带在线 EKF 附着估计的对接路面 DLC MIL；以及第 V-D 节与 Table VII 基于 S32K144 MCU 的低附着 DLC 实时 Controller-HIL。",
    )

    # R2 C7
    add_divider(doc)
    add_comment(
        doc,
        "Comment-7（审稿人意见 7）：",
        "请展示并说明 QP 求解器及其求取全局最优解的效率。",
    )
    add_prose(
        doc,
        "[[B:Response-7（回复 7）：]]感谢提出这一审稿建议。上层集成 MPC 二次规划式 (31)–(32d) 与下层两个四变量分配二次规划式 (36) 和式 (38) 均为关于决策变量的严格凸 QP 问题，从数学上保证存在唯一全局最优解。在 NXP S32K144 MCU 上，所部署嵌入式有效集 QP 求解器平均仅需 1.54 次迭代，其中 76.3% 的步长在单次迭代内收敛，单步平均计算耗时 5.15 ms 且全程零超时。",
    )
    add_prose(doc, "修改稿第 7 页（Section III-D）与第 12 页（Section V-D）的 QP 数学形式与实机效率统计如下：")
    add_quote_eq(
        doc,
        ["min_{[[B:z]]}  J = ∑_{j=1}^{N_{p}} ‖ [[B:ξ]](k+j) − [[B:ξ]]_{ref}(k+j) ‖_{[[B:Q]]}^{2} + ∑_{j=0}^{N_{c}−1} ‖ Δ[[B:u]](k+j) ‖_{[[B:R]]}^{2} + ∑_{i∈I} w_{i}s_{i}"],
        "(31)",
    )
    add_quote_text(doc, "受限于（subject to）：")
    add_quote_eq(doc, ["[[B:ζ]](k+j+1) = Ã[[B:ζ]](k+j) + B̃Δ[[B:u]](k+j) + D̃[[B:w]](k+j)"], "(32a)")
    add_quote_eq(doc, ["|Δ[[B:u]](k+j)| ≤ Δ[[B:u]]_{max}^{(j)},   j = 0, …, N_{c} − 1"], "(32b)")
    add_quote_eq(doc, ["[[B:u]]_{min}(k) ≤ [[B:u]](k+j) ≤ [[B:u]]_{max}(k),   j = 0, …, N_{c} − 1"], "(32c)")
    add_quote_eq(
        doc,
        [
            "|r(k+j)| ≤ r_{max} + ε_{r}s_{r},     |α_{r}(k+j)| ≤ α_{r,max} + ε_{α}s_{α}",
            "|LTR_{p}(k+j)| ≤ LTR_{m} + ε_{LTR}s_{LTR},     |e_{y,c}(k+j)| ≤ e_{y,m} − Δd + ε_{e}s_{env}   (j = 1, …, N_{p})",
        ],
        "(32d)",
    )
    add_quote_text(
        doc,
        "[[B:Section V-D（第 12 页）：]]在 Fig. 19 所示 12.42-s 实时运行全程中，TTI-MPC 平均耗时 5.15 ms，峰值 8.96 ms（99 分位 7.13 ms），每一周期均满足 10.0-ms 截止时间且零超时。由于在约束收紧前逐步释放稳定控制权，TTI-MPC 将有效集 QP 平均迭代次数降至 1.54 次（76.3% 的步长在 1 次迭代内收敛）；相比之下，Static-MPC 因约束突兀激活而在 9.15 s 处出现 10.11-ms 超时。",
    )

    # =========================================================================
    # Section 4: Reviewer #3
    # =========================================================================
    add_section_heading(doc, "4  致审稿人 #3（Reviewer #3）回复", page_break=True)
    add_comment(
        doc,
        "审稿人 #3 总评：",
        "本文针对配备主动前轮转向、半主动悬架和差动制动系统的多执行器电动汽车提出了一种底盘协同控制策略：上层采用 MPC 协调防侧翻、防侧偏与路径跟踪，下层分配为转向、制动与磁流变减振器指令。选题契合本刊范围并具实用工程价值，但现稿在机理深度、验证充分度及实现依据方面仍存在问题，尚不能满足发表要求，以下意见供作者修改参考。",
    )
    add_prose(doc, "[[B:回复综述：]]由衷感谢审稿人 #3 细致且切中要害的技术评议。我们已逐项深度修改并自洽回应如下。")

    # R3 C1
    add_divider(doc)
    add_comment(
        doc,
        "Comment-1（审稿人意见 1）：",
        "总体控制框架仍属于传统分层底盘集成控制结构（上层计算广义目标、下层分配至执行器）；基于 MPC 软约束松弛变量、AFS/DYC 协调、半主动悬架控制及 QP 优化分配等均已在现有车辆稳定性研究中广泛讨论。",
    )
    add_prose(
        doc,
        "[[B:Response-1（回复 1）：]]感谢坦诚批评。我们用两项全新核心机理替代了传统静态边界与经验式权重缩放：首先，NFL-GRU 减振器模型每步运行在线端点电流前推滚动，向控制上下层供给迟滞感知动态耗散边界，见式 (21)–(22) 与 Table III，并构造无需逆网络训练的精确端点插值逆映射，见式 (40)；其次，基于式 (23)–(28) 的四状态非线性横摆–侧倾 TTI 指标，通过式 (34) 在线调度 AFS 与 DYC 增量权重。",
    )
    add_prose(doc, "修改稿第 8 页（Table III）与第 10 页（Table V）通过减振器台架基准测试与闭环边界消融量化了相对静态方案的实质性增益：")
    add_quote_text(
        doc,
        "如 Table III 所示，NFL-GRU 无需多子步 ODE 数值积分即可取得最低的综合 NRMSE 与 RMSE。… 通过依据实时 GRU 隐状态在线更新 Ω_{k}，NFL-GRU 彻底消除了上层指令越界，大幅削减了闭环力矩与单角阻尼力跟踪误差，并将电流变化率降低 58.4%，避免了高频开关震荡。",
    )
    add_three_line_table(
        doc,
        "Table III（第 8 页）：相同参数量预算下 CDC 减振器模型精度对比",
        ["模型 (Model)", "NRMSE (%)", "RMSE (N)", "参数量 (Parameters)"],
        [
            ["NFL-GRU (本文方法)", "[[B:10.00]]", "[[B:46.44]]", "2073"],
            ["NFL-MLP", "11.62", "53.93", "2065"],
            ["NLCSNN [44]", "12.58", "58.44", "2076"],
        ],
        [5.4, 3.4, 3.4, 3.8],
        blue_cols={1, 2, 3},
    )

    # R3 C2
    add_divider(doc)
    add_comment(
        doc,
        "Comment-2（审稿人意见 2）：",
        "MPC 问题被构造为带松弛变量的软约束二次规划。尽管设置了较大惩罚权重，但在数学上并不能保证防侧翻、防侧偏或车道边界约束永远刚性满足。",
    )
    add_prose(
        doc,
        "[[B:Response-2（回复 2）：]]完全赞同审稿人指出的这一数学性质：软约束 MPC 确实无法保证物理状态约束绝对刚性不越界。我们在全文删去了“绝对保证不侧翻”等夸大表述，在 Table VI 中如实透明披露了载荷超限测试下的阈值暴露时间，具体为 100 kg 与 150 kg 均为 0.00 s，200 kg 为 0.09 s，并在第 13 页第 VI 节将模型失配下的形式化闭环稳定性证明明确列为未来工作：",
    )
    add_quote_text(doc, "未来工作将重点推进实车试验场测试以及模型失配条件下的形式化闭环稳定性分析。")

    # R3 C3
    add_divider(doc)
    add_comment(
        doc,
        "Comment-3（审稿人意见 3）：",
        "公式 (38c) 中因子 (γ) 用于缩放执行器可用范围，同时目标函数对其使用施加惩罚；但图 10 将其标注为“激活因子（activation factor）”可能产生误导，因为该缩放因子代表的是可用控制权限而非实际控制指令或能量利用。",
    )
    add_prose(
        doc,
        "[[B:Response-3（回复 3）：]]感谢指出这一概念歧义。我们在本次重构中彻底取消了权限缩放因子 [[B:γ]]、原约束 (38c) 及原图 10，改为在凸 MPC 目标函数内直接由归一化风险因子 η ∈ [0, 1] 连续调度执行器增量权重，详见第 7 页第 III-D 节：",
    )
    add_quote_eq(
        doc,
        ["min_{[[B:z]]}  J = ∑_{j=1}^{N_{p}} ‖ [[B:ξ]](k+j) − [[B:ξ]]_{ref}(k+j) ‖_{[[B:Q]]}^{2} + ∑_{j=0}^{N_{c}−1} ‖ Δ[[B:u]](k+j) ‖_{[[B:R]]}^{2} + ∑_{i∈I} w_{i}s_{i}"],
        "(31)",
    )
    add_quote_eq(
        doc,
        [
            "R_{Δδ}(k) = R_{Δδ0} · 10^{+η(k)}",
            "R_{M_{z}}(k) = R_{M_{z}0} · 10^{−η(k)}",
        ],
        "(34)",
    )

    # R3 C4
    add_divider(doc)
    add_comment(
        doc,
        "Comment-4（审稿人意见 4）：",
        "文中声称控制目标层级依次为防侧翻、防侧偏与路径跟踪，但 Table IV 中横向误差约束松弛权重反而高于 LTR 惩罚权重。若横向误差代表车道保持安全而非普通跟踪性能，应在公式与行文中予以清晰区分。",
    )
    add_prose(
        doc,
        "[[B:Response-4（回复 4）：]]感谢指正这一逻辑不一致之处。现已将目标函数式 (31) 中的常规二次路径跟踪误差最小化，与式 (14) 中由式 (32d) 变量 s_{env} 软化的四车身角点矩形道路边界安全包络约束清晰分离；同时在第 9 页 Table IV 中调整归一化松弛权重，DLC 工况设为 [2000, 2000, 2000, 2000]，鱼钩工况设为 [100, 100, 10000, 0.001]，确保防侧翻工况下侧翻安全占据绝对主导优先级。",
    )
    add_prose(doc, "修改稿第 4 页与第 7 页（Sections III-A 与 III-D）给出了明确区分后的道路边界安全约束：")
    add_quote_eq(
        doc,
        [
            "e_{y,min} + Δd  ≤  e_{y} + a_{f}e_{ψ} − κa_{f}^{2}/2  ≤  e_{y,max} − Δd",
            "e_{y,min} + Δd  ≤  e_{y} − a_{r}e_{ψ} − κa_{r}^{2}/2  ≤  e_{y,max} − Δd",
        ],
        "(14)",
    )
    add_quote_text(doc, "其中 Δd = W_{v}/2 + e_{s} 综合了车体半宽 W_{v}/2 与道路边界安全裕度 e_{s}。")
    add_quote_eq(
        doc,
        [
            "|r(k+j)| ≤ r_{max} + ε_{r}s_{r},     |α_{r}(k+j)| ≤ α_{r,max} + ε_{α}s_{α}",
            "|LTR_{p}(k+j)| ≤ LTR_{m} + ε_{LTR}s_{LTR},     |e_{y,c}(k+j)| ≤ e_{y,m} − Δd + ε_{e}s_{env}   (j = 1, …, N_{p})",
        ],
        "(32d)",
    )

    # R3 C5
    add_divider(doc)
    add_comment(
        doc,
        "Comment-5（审稿人意见 5）：",
        "针对文中所称极限工况，侧翻与轮胎力机理被过度简化。公式 (24) 中预测 LTR 仅基于侧倾角与抗侧倾力矩的准静态表达，而工况为低附着 100 km/h 剧烈双移线，包含强瞬态侧倾动力学。应将控制器内部预测 LTR 与高保真 CarSim 模型输出 LTR 进行对比并给出预测误差。",
    )
    add_prose(
        doc,
        "[[B:Response-5（回复 5）：]]感谢建议。我们已将控制器内部预测 LTR 升级为同时计及 (mh_{g} − m_{s}h_{s})a_{y} 与瞬态阻尼力矩 M_{d} 的动态式 (12)，并在第 9–10 页第 V-B 节与 Fig. 9(b) 中与 CarSim 高保真输出开展了直接对比：",
    )
    add_quote_eq(
        doc,
        ["LTR_{p} = (2 / (mgt_{w})) · [ (mh_{g} − m_{s}h_{s})a_{y} + K_{t}φ + M_{d} ]"],
        "(12)",
    )
    add_quote_text(
        doc,
        "由于式 (12) 直接计及抗侧倾阻尼力矩 M_{d} 与侧向加速度动态而非仅依赖准静态侧倾角，LTR_{p} 与 CarSim 真值高度吻合（R^{2} = 0.9933），并在 |LTR| = 0.65 处提供清晰的超前预警，预测误差相比忽略 M_{d} 减小 61.0%，相比准静态估计减小 82.9%。",
    )

    # R3 C6
    add_divider(doc)
    add_comment(
        doc,
        "Comment-6（审稿人意见 6）：",
        "下层分配仍缺少关键执行器可行性考虑，如制动分配中缺少对车轮滑移率与 ABS/ESC 介入的充分讨论；磁流变减振器分配中采用了与速度相关的权重，当活塞速度趋近于零时可能出现奇异性。",
    )
    add_prose(
        doc,
        "[[B:Response-6（回复 6）：]]感谢指正这一奇异性隐患。针对半主动悬架分配，我们已将原速度倒数权重替换为式 (39) 的归一化动态力域范围矩阵 [[B:Γ]]_{d}，并在活塞零速邻域 |F_{ij}^{I_{max}} − F_{ij}^{I_{min}}| ≤ 10^{−6} N 时按式 (40) 保持上一周期电流，从根本上消除了除零奇异；对于制动分配，通过式 (18) 的每轮摩擦椭圆限值与式 (36)–(37) 的附着载荷加权保护轻载车轮，而显式轮速滑移率闭环及硬件 ABS/ESC 仲裁尚未纳入当前虚拟化执行器架构，将在第 13 页第 VI 节所述的未来实车试验场测试中予以集成验证。",
    )
    add_prose(doc, "修改稿第 7–8 页（Sections IV-B 与 IV-C）中的下层分配方程如下：")
    add_quote_eq(
        doc,
        ["min_{0≤[[B:u]]_{DB}≤[[B:u]]_{DB}^{max}}  J_{DB} = ‖ [[B:B]]_{m}[[B:u]]_{DB} − M_{z}^{ref} ‖^{2} + ρ_{m}[[B:u]]_{DB}^{T}[[B:Γ]]_{b}[[B:u]]_{DB} + ρ_{b}‖ [[B:u]]_{DB} − [[B:u]]_{DB}^{−} ‖^{2}"],
        "(36)",
    )
    add_quote_eq(
        doc,
        ["[[B:Γ]]_{b} = (R_{e}μ)^{−2} diag( F_{z,fl}^{−2}, F_{z,rl}^{−2}, F_{z,fr}^{−2}, F_{z,rr}^{−2} )"],
        "(37)",
    )
    add_quote_eq(
        doc,
        ["min_{[[B:u]]_{CDC}}  J_{CDC} = ‖ [[B:B]]_{c}[[B:u]]_{CDC} − M_{d}^{ref} ‖^{2} + ρ_{d}[[B:u]]_{CDC}^{T}[[B:Γ]]_{d}[[B:u]]_{CDC} + ρ_{c}‖ [[B:u]]_{CDC} − [[B:u]]_{CDC}^{−} ‖^{2}"],
        "(38)",
    )
    add_quote_eq(
        doc,
        ["[[B:Γ]]_{d} = c · diag( s_{fl}^{−2}, s_{rl}^{−2}, s_{fr}^{−2}, s_{rr}^{−2} ),     s_{ij} = F_{dij}^{u} − F_{dij}^{l}"],
        "(39)",
    )
    add_quote_eq(
        doc,
        ["I_{ij}(k) = I_{min} + (I_{max} − I_{min}) sat_{[0,1]}( λ_{ij}(k) ),     λ_{ij}(k) = (F_{des,ij}(k) − F_{ij}^{I_{min}}(k)) / (F_{ij}^{I_{max}}(k) − F_{ij}^{I_{min}}(k))"],
        "(40)",
    )
    add_quote_text(doc, "当零速附近出现 |F_{ij}^{I_{max}} − F_{ij}^{I_{min}}| ≤ 10^{−6} N 时，直接保持上一拍控制电流。")

    # R3 C7
    add_divider(doc)
    add_comment(
        doc,
        "Comment-7（审稿人意见 7）：",
        "HIL 验证颇具价值，但对支撑全文结论仍不够充分。文稿仅给出了附着系数 0.4、目标车速 100 km/h 的单一代表性双移线工况，尚不足以全面证明方法的鲁棒性与工程适用性。",
    )
    add_prose(
        doc,
        "[[B:Response-7（回复 7）：]]感谢意见。我们围绕 NI PXIe-1071/PXIe-8135 实时仿真目标机、500-kbps CAN 总线与 NXP S32K144 MCU 在第 V-D 节 10-ms 控制周期下全面重建了硬件在环实验台，并与第 V-A 节 MTS 减振器台架特性标定、第 V-B 节变载荷鱼钩防侧翻 MIL 以及第 V-C 节附在线 EKF 附着估计的对接路面 DLC MIL 共同构成完整多场景验证体系。",
    )
    add_prose(doc, "修改稿第 11–12 页（Section V-D 与 Table VII）中的实机 HIL 闭环对比结果如下：")
    add_quote_text(
        doc,
        "由于 TTI-MPC 在横摆角速度饱和前超前介入，同时借助对数权重调度抑制前轮转向过度增长，其相比 Static-MPC 将峰值横向误差 e_{y,max} 降低 37.7%、横向均方根误差 e_{y,RMS} 降低 61.8%、峰值前轮转角降低 48.6%，并实现终值误差收敛至 0.014 m、横摆角速度上限控制在 10.71 °/s、最低车速维持 85.81 km/h，同时将尾部残余制动拖滞力矩抑制至 25.2 N·m。",
    )
    add_three_line_table(
        doc,
        "Table VII（第 12 页）：DLC90-μ0.40 实时 HIL 闭环性能汇总",
        ["控制器 (Controller)", "e_{y,max} (m)", "e_{y,RMS} (m)", "δ_{max} (°)"],
        [
            ["Fixed-MPC", "4.328", "2.271", "38.55"],
            ["Static-MPC", "2.996", "1.442", "38.62"],
            ["TTI-MPC", "[[B:1.868]]", "[[B:0.552]]", "[[B:19.84]]"],
        ],
        [4.8, 3.8, 3.8, 3.6],
        blue_cols={1, 2, 3},
    )

    # R3 C8
    add_divider(doc)
    add_comment(
        doc,
        "Comment-8（审稿人意见 8）：",
        "本文对比了无控制、标准 MPC 与所提 PMPC，但标准 MPC 基线描述不够详尽（包括约束、权重与可用执行器等）。应补充消融实验（如无优先级缩放因子、无磁流变悬架贡献、无差动制动干预及固定执行器优先级策略等），并有必要与近期更强的鲁棒 MPC 或非线性 MPC 进行对比。",
    )
    add_prose(
        doc,
        "[[B:Response-8（回复 8）：]]感谢宝贵建议。全部基线控制器现已在第 9 页 Table IV 中严格对齐参数与执行器权限：[[B:Fixed-MPC]] 作为无风险调度消融对应 η ≡ 0，[[B:Static-MPC]] 复现 Zeng 等人 [32] 的解析静态包络风险调度基线，[[B:TTI-MPC]] 仅隔离耦合横摆–侧倾 TTI 调度机理。同时我们补充了三组受控消融实验：第 8 页 Table III 中同参数量预算下 NFL-GRU 对比静态 NFL-MLP 及 NLCSNN [44] 的减振器建模对比；第 10 页 Table V 中 NFL-GRU 对比 Static-LUT 的闭环防侧翻可行域消融；以及第 9–10 页动态 LTR 含与不含 M_{d} 使得预测误差降低 61.0% 的误差对比消融。在单核 MCU 算力约束下，未在闭环实验中直接部署在 Section I 通过 Ricco 等人 [19] 评述的全非线性 MPC 或鲁棒 MPC 对比，相关对比将在后续算力拓展研究中开展。",
    )

    # R3 C9
    add_divider(doc)
    add_comment(
        doc,
        "Comment-9（审稿人意见 9）：",
        "所提 MPC 的实时可行性尚未充分证明。文稿提及控制器以 10 ms 采样周期运行于 NI PXI 实时目标机，但未报告 QP 求解器、处理器配置、平均/最大求解时间或迭代次数。实时性既为 HIL 实验的核心优势，应当补充上述数据。",
    )
    add_prose(
        doc,
        "[[B:Response-9（回复 9）：]]感谢指正。修改稿第 11–12 页第 V-D 节已完整补充硬件平台规格、有效集 QP 迭代次数分布、单步周期耗时与内存占用数据：",
    )
    add_quote_text(
        doc,
        "实验台架由 NI PXIe-1071 机箱与 NI PXIe-8135 实时控制器（以 1 kHz 运行 CarSim 与 NFL-GRU 被控对象）和 NXP S32K144 车规级 MCU 通过 NI PXI-8513 500-kbps CAN 总线在 T_{c} = 10 ms 下对接构成。… 在 Fig. 19 所示 12.42-s 实时运行全程中，TTI-MPC 平均耗时 5.15 ms，峰值 8.96 ms（99 分位 7.13 ms），每一周期均满足 10.0-ms 截止时间且零超时。由于在约束收紧前逐步释放稳定控制权，TTI-MPC 将有效集 QP 平均迭代次数降至 1.54 次（76.3% 的步长在 1 次迭代内收敛）；相比之下，Static-MPC 因约束突兀激活而在 9.15 s 处出现 10.11-ms 超时。所部署固件占用 S32K144 MCU 28.5% Flash 与 37.14 KB（共 64 KB）静态 SRAM。",
    )

    # R3 C10
    add_divider(doc)
    add_comment(
        doc,
        "Comment-10（审稿人意见 10）：",
        "论文表达仍需进一步打磨。部分插图较为拥挤且图例字号偏小（尤其执行器相关图）；应对全篇公式与表格中的变量、上下标、单位及符号规范逐一核查；同时应更一致地界定“路径跟踪（path tracking）”、“车道保持安全（lane keeping safety）”和“环境约束（environmental constraints）”的关系，并对英文行文精细润色以避免过度声明。",
    )
    add_prose(
        doc,
        "[[B:Response-10（回复 10）：]]感谢这些细致入微的修改意见。我们按双栏期刊统一版面尺寸重新绘制了全部 19 幅插图，放大图例字号并拆分为清晰的状态/执行器子图面板；全局统一校验了 Tables I–VII 与公式 (1)–(41) 的所有变量、上下标及单位符号；在目标函数与约束中严格区分式 (31) 的二次路径跟踪误差与式 (14)、式 (32d) 的四车身角点道路边界安全包络；并对全文英文进行了精细润色，删除所有夸大或绝对化表述。",
    )

    add_divider(doc)
    add_prose(
        doc,
        "经过上述全面深入的修改，我们谨将本论文重新提交至 [[I:IEEE Transactions on Vehicular Technology]] 供贵刊进一步审议。",
        before=6,
        after=8,
    )
    add_prose(doc, "此致\n敬礼！\nSincerely,", before=2, after=6)

    # Signature 2-col table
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
        "[[B:刘巧斌（Qiaobin Liu）]]（通信作者）\n华南理工大学（South China University of Technology）\n中国广州 510640\nEmail: [[U:liuqiaobin@scut.edu.cn]]",
        size_pt=10.0,
    )
    p_r = c_r.paragraphs[0]
    set_para_spacing(p_r, before=0, after=0, line=1.18)
    add_rich_runs(
        p_r,
        "[[B:胡川（Chuan Hu）]]（共同通信作者）\n上海交通大学机械与动力工程学院\n中国上海 200240\nEmail: [[U:chuan.hu@sjtu.edu.cn]]",
        size_pt=10.0,
    )

    doc.save(OUT_DOCX)
    print("DOCX_WRITTEN_OK", OUT_DOCX, OUT_DOCX.stat().st_size)


if __name__ == "__main__":
    build()
