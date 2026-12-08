import pathlib
import re
import shutil
import subprocess
import zipfile
import fitz

MANUSCRIPT_DIR = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_marked_1206")
LETTER_TEX = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\Letter_of_Response_VT-2026-04032.tex")
OUT_ZIP = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Overleaf_VT-2026-04032_TTI_1208.zip")
VERIFY_DIR = pathlib.Path(r"C:\Users\user\.gemini\antigravity\brain\482fa31f-f83e-4864-9289-e216583ec296\scratch\overleaf_verify")
TECTONIC = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\_tools\tectonic.exe")


def build_zip():
    clean_tex = MANUSCRIPT_DIR / "main_TVT_TTI.tex"
    resp_tex = MANUSCRIPT_DIR / "main_TVT_TTI_Response.tex"
    cls_file = MANUSCRIPT_DIR / "IEEEtran.cls"
    abrv_bib = MANUSCRIPT_DIR / "IEEEabrv.bib"
    ref_bib = MANUSCRIPT_DIR / "references_tti.bib"

    tex_src = clean_tex.read_text(encoding="utf-8")
    imgs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex_src)
    # Deduplicate while preserving order
    unique_imgs = list(dict.fromkeys(imgs))
    assert len(unique_imgs) == 44, f"Expected 44 images, found {len(unique_imgs)}"

    pdf_cnt = sum(1 for im in unique_imgs if im.lower().endswith(".pdf"))
    png_cnt = sum(1 for im in unique_imgs if im.lower().endswith(".png"))
    print(f"IMAGES: total={len(unique_imgs)}, pdf={pdf_cnt}, png={png_cnt}")

    entries = [
        (clean_tex, "main_TVT_TTI.tex"),
        (resp_tex, "main_TVT_TTI_Response.tex"),
        (LETTER_TEX, "Letter_of_Response_VT-2026-04032.tex"),
        (cls_file, "IEEEtran.cls"),
        (abrv_bib, "IEEEabrv.bib"),
        (ref_bib, "references_tti.bib"),
    ]
    for rel in unique_imgs:
        src = MANUSCRIPT_DIR / rel
        assert src.exists(), f"Missing image: {src}"
        entries.append((src, rel.replace("\\", "/")))

    if OUT_ZIP.exists():
        OUT_ZIP.unlink()

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in entries:
            zf.write(src, arcname=arcname)

    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        names = zf.namelist()
        assert len(names) == 50, f"Expected 50 entries, got {len(names)}"
    print(f"ZIP_BUILT: {OUT_ZIP} size={OUT_ZIP.stat().st_size} entries={len(names)}")


def compile_in_cleanroom():
    if VERIFY_DIR.exists():
        shutil.rmtree(VERIFY_DIR)
    VERIFY_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        zf.extractall(VERIFY_DIR)

    for tex_name in ["main_TVT_TTI.tex", "main_TVT_TTI_Response.tex", "Letter_of_Response_VT-2026-04032.tex"]:
        res = subprocess.run(
            [str(TECTONIC), "-X", "compile", str(VERIFY_DIR / tex_name), "--keep-logs"],
            cwd=str(VERIFY_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert res.returncode == 0, f"{tex_name} failed:\n{res.stdout}\n{res.stderr}"
        log = (VERIFY_DIR / tex_name.replace(".tex", ".log")).read_text(encoding="utf-8", errors="replace")
        overfull = [ln for ln in log.splitlines() if "Overfull" in ln]
        undef = [
            ln for ln in log.splitlines()
            if ("undefined" in ln or "There were" in ln or "Object @equation" in ln)
            and "Font shape" not in ln
        ]
        print(f"COMPILED {tex_name:36s}: exit={res.returncode} overfull={len(overfull)} undef={len(undef)}")
        assert len(overfull) == 0, f"Overfull in {tex_name}: {overfull}"
        assert len(undef) == 0, f"Undef in {tex_name}: {undef}"

    d_clean = fitz.open(str(VERIFY_DIR / "main_TVT_TTI.pdf"))
    d_resp = fitz.open(str(VERIFY_DIR / "main_TVT_TTI_Response.pdf"))
    d_ltr = fitz.open(str(VERIFY_DIR / "Letter_of_Response_VT-2026-04032.pdf"))
    diffs = [i + 1 for i in range(min(len(d_clean), len(d_resp))) if len(d_clean[i].get_text().splitlines()) != len(d_resp[i].get_text().splitlines())]
    ltr_txt = "\n".join(p.get_text() for p in d_ltr)
    ltr_imgs = sum(len(p.get_images()) for p in d_ltr)
    clean_p, resp_p, ltr_p = len(d_clean), len(d_resp), len(d_ltr)
    d_clean.close()
    d_resp.close()
    d_ltr.close()
    print(f"PDF_CHECK: clean={clean_p}p resp={resp_p}p diffs={diffs} ltr={ltr_p}p ltr_imgs={ltr_imgs} qmarks={'??' in ltr_txt}")
    assert clean_p == 14 and resp_p == 14 and diffs == []
    assert ltr_p == 18 and ltr_imgs == 0 and ("??" not in ltr_txt)

    # Clean up temporary verification folder after verification passes
    shutil.rmtree(VERIFY_DIR)
    print("CLEANROOM_VERIFY_PASSED_AND_CLEANED")


if __name__ == "__main__":
    build_zip()
    compile_in_cleanroom()
