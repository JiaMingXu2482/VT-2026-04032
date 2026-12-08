# 06_Paper_Writing_and_Response

Paper writing specifications, IEEE TVT plotting guidelines, response-letter specs, automation scripts, and finalized deliverables for **VT-2026-04032** (*Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS*).

## Contents

### 1. `guides/` (14 specifications & planning documents)
- **Figure style & plotting specs**: `FIGURE_STYLE.md`, `FIGURE_MASTER_PLAN.md`, `FIGURE_DELIVERY_HANDOFF.md`, `SECTION_V_MIL_FIGURE_PLAN.md`
- **Paper writing & LaTeX/Word specs**: `PROJECT_AGENTS.md`, `TEX_AGENTS.md`, `WRITER_HANDOFF_NOTES.md`, `PAPER_PLANNER_HANDOFF.md`, `REVISION_PLAN.md`, `TIV_TVT_writing_pattern.md`, `OVERLEAF_EN_PACKAGE_PLAN.md`, `OVERLEAF_PACK_GUIDE.md`
- **Response & blue-markup specs**: `RESPONSE_AND_MARKUP_SPEC.md`, `VT-2026-04032_review_comments_original.txt`

### 2. `scripts/` (6 automation scripts)
- `make_marked_tex.py`: Generates `main_TVT_TTI_Response.tex` from clean `main_TVT_TTI.tex` with page-identical blue markup (`\rev`, `\revcap`, math-mode `\begingroup\color{revblue}...\endgroup`).
- `build_response_en_docx.py` / `build_response_zh_docx.py`: Generates natively editable English & Chinese Word response letters (`python-docx`).
- `build_overleaf_zip.py`: Builds the self-contained 50-file `Overleaf_VT-2026-04032_TTI_1208.zip` (40 vector PDF figures + 4 PNG figures) and verifies clean-room compilation.
- `assemble_en.py`, `make_frame_en.py`: Section assembly and framework diagram generator helpers.

### 3. `manuscript_and_response/` (12 finalized deliverables)
- **Clean manuscript**: `main_TVT_TTI.tex`, `main_TVT_TTI.pdf` (14 pages, IEEEtran 10-pt)
- **Blue marked-up manuscript**: `main_TVT_TTI_Response.tex`, `main_TVT_TTI_Response.pdf` (14 pages, line-for-line parity)
- **Bibliography & class**: `IEEEtran.cls`, `IEEEabrv.bib`, `references_tti.bib`
- **Letter of Response**: `Letter_of_Response_VT-2026-04032.tex`, `.pdf` (18 pages), `.docx` (English), `_zh.docx` (Chinese)
- **Overleaf Upload Package**: `Overleaf_VT-2026-04032_TTI_1208.zip`
