"""Assemble the manuscript DOCX (and a Markdown twin) from text files + result files.

Text files live in manuscript/text/NN_*.md  (markdown-lite).  Directives:
    ![[fig:KEY|caption]]            figure from figures/<FIGMAP[KEY]>.png
    [[tab:KEY|caption|note]]        table from tables/<TABMAP[KEY]>.csv
Placeholders <<NAME>> must all resolve (static facts, result numbers, <<FIG_KEY>> / <<TAB_KEY>> numbers).
Citations [@key; @key2] must be keys of literature/references_verified.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from ..utils import PKG_ROOT
from .citations import Citations
from .docx_builder import DocBuilder
from .facts import resolve

FIGMAP = {"workflow": "fig01_workflow", "n1shift": "fig02_n1_measurement_shift", "main": "fig03_main_results", "degradation": "fig04_degradation",
          "curves": "fig05_n1_roc_pr", "calibration": "fig06_n1_calibration", "ablation": "fig07_ablation", "robust": "fig08_robustness",
          "efficiency": "fig09_efficiency", "cd": "fig10_critical_difference", "mtrs": "fig11_mtrs_vs_degradation", "error": "fig12_error_analysis",
          "s2exposure": "fig13_stage2_exposure", "s2scen": "fig14_stage2_scenarios", "s2forest": "fig15_stage2_forest", "s2workflow": "fig16_stage2_workflow", "s2sweep": "fig17_stage2_sweep", "s3floor": "fig18_stage3_floor", "s4cpm": "fig19_stage4_cpm", "s4workflow": "fig20_stage4_workflow"}
TABMAP = {"testbeds": "table01_testbeds", "main": "table02_main_results", "paired": "table03_paired_tests", "n1boot": "table04_n1_cluster_bootstrap",
          "ablation": "table05_ablation", "robust": "table06_robustness_severity", "trainsize": "table07_robustness_trainsize", "tuned": "table08_tuned_baselines",
          "efficiency": "table09_efficiency", "diag": "table10_diagnostic", "scen": "table11_c_scenarios", "methods": "table00_methods", "hyp": "table12_hypotheses", "decomp": "table13_n1_rate_component", "cluster": "table14_cluster_sensitivity", "maskedval": "table15_masked_validation",
          "s2main": "table16_stage2_main", "s2stress": "table17_stage2_stress", "s2diag": "table18_stage2_diagnostic", "s2scen": "table19_stage2_scenarios", "s2hyp": "table20_stage2_hypotheses", "s2assoc": "table21_association_shift_audit", "s2sweep": "table22_stage2_sweep", "s2shape": "table23_stage2_shape", "s3floor": "table24_stage3_floor", "s3heldout": "table25_stage3_heldout", "s3detect": "table26_stage3_detection", "s3hyp": "table27_stage3_hypotheses", "s3natural": "table28_stage3_natural", "s3policy": "table29_stage3_policy", "s3tau": "table30_stage3_threshold", "s4hyp": "table31_stage4_hypotheses", "s4scen": "table32_stage4_scenarios", "s4natural": "table33_stage4_natural", "screenpower": "table34_screen_power", "s5icu": "table35_icu_targets", "icugaps": "table36_icu_presence_gaps", "icusens": "table37_icu_sensitivity"}
DIRECTIVE = re.compile(r"^(!?)\[\[(fig|tab):([a-z0-9]+)\|(.*?)(?:\|(.*))?\]\]\s*$")


def split_blocks(text: str):
    blocks, para = [], []
    def flush():
        nonlocal para
        if para: blocks.append(("p", " ".join(para))); para = []
    lines = text.split("\n"); i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        m = DIRECTIVE.match(ln)
        if m: flush(); blocks.append((m.group(2), (m.group(3), m.group(4), m.group(5) or ""))); i += 1; continue
        if not ln.strip(): flush(); i += 1; continue
        if ln.startswith("### "): flush(); blocks.append(("h3", ln[4:])); i += 1; continue
        if ln.startswith("## "): flush(); blocks.append(("h2", ln[3:])); i += 1; continue
        if ln.startswith("# "): flush(); blocks.append(("h1", ln[2:])); i += 1; continue
        if ln.startswith("- "):
            flush(); items = []
            while i < len(lines) and lines[i].startswith("- "):
                cur = lines[i][2:]; i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip(): cur += " " + lines[i].strip(); i += 1
                items.append(cur)
            blocks.append(("ul", items)); continue
        if re.match(r"^\d+\. ", ln):
            flush(); items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append(re.sub(r"^\d+\. ", "", lines[i])); i += 1
            blocks.append(("ol", items)); continue
        para.append(ln.strip()); i += 1
    flush(); return blocks


def number_floats(texts: list[str]):
    figs, tabs = [], []
    for t in texts:
        for ln in t.split("\n"):
            m = DIRECTIVE.match(ln.rstrip())
            if m: (figs if m.group(2) == "fig" else tabs).append(m.group(3))
    fn = {k: i + 1 for i, k in enumerate(dict.fromkeys(figs))}; tn = {k: i + 1 for i, k in enumerate(dict.fromkeys(tabs))}
    return fn, tn


def build(cfg, facts: dict, text_files: list[Path], front: dict, out_docx: Path, out_md: Path, line_numbers=True, access=None,
          supp_files: list[Path] | None = None, supp_front: dict | None = None, out_supp_docx: Path | None = None, out_supp_md: Path | None = None):
    """Main manuscript, and optionally a separate supplement.  Floats of the supplement are numbered S1, S2, ...; a placeholder
    <<FIG_KEY>> / <<TAB_KEY>> resolves to the number in whichever document the float lives in ("3" or "S3"), so the text writes
    "Table <<TAB_KEY>>" in both documents.  Each document has its own reference list."""
    raw = {p.name: p.read_text() for p in text_files}; raw_s = {p.name: p.read_text() for p in (supp_files or [])}
    fn, tn = number_floats(list(raw.values())); fns, tns = number_floats(list(raw_s.values()))
    clash = (set(fn) & set(fns)) | (set(tn) & set(tns)); assert not clash, f"float declared in both documents: {clash}"
    facts = {**facts, **{f"FIG_{k.upper()}": str(v) for k, v in fn.items()}, **{f"TAB_{k.upper()}": str(v) for k, v in tn.items()},
             **{f"FIG_{k.upper()}": f"S{v}" for k, v in fns.items()}, **{f"TAB_{k.upper()}": f"S{v}" for k, v in tns.items()}}
    info = _render(cfg, facts, raw, front, out_docx, out_md, fn, tn, "", line_numbers, access)
    if raw_s:
        info_s = _render(cfg, facts, raw_s, supp_front, out_supp_docx, out_supp_md, fns, tns, "S", line_numbers, access)
        info["supplement"] = {"n_refs": info_s["n_refs"], "figs": info_s["figs"], "tabs": info_s["tabs"], "cited": info_s["cited"]}
    return info


def _render(cfg, facts, raw, front, out_docx, out_md, fn, tn, prefix, line_numbers, access):
    cites = Citations(); b = DocBuilder(line_numbers=line_numbers, header_text=front.get("running_title")); md = []
    # ---- front matter
    b.title(front["title"]); md.append(f"# {front['title']}\n")
    for ln in front.get("author_lines", []): b.center(ln, 10.5); md.append(ln + "\n")
    b.center("", 4)
    for h, body in front.get("abstract_blocks", []):
        b.para(f"**{h}** " + resolve(body, facts, access=access) if h else resolve(body, facts, access=access), spacing=1.15); md.append(f"**{h}** {resolve(body, facts, access=access)}\n")
    if front.get("keywords"): b.para("**Keywords:** " + front["keywords"], spacing=1.15); md.append(f"**Keywords:** {front['keywords']}\n")
    # ---- body
    for name in sorted(raw):
        text = resolve(raw[name], facts, access=access)
        for kind, c in split_blocks(text):
            if kind in ("h1", "h2", "h3"):
                b.heading(c, int(kind[1])); md.append("#" * int(kind[1]) + " " + c + "\n")
            elif kind == "p":
                s = cites.render(c); b.para(s); md.append(s + "\n")
            elif kind == "ul": 
                its = [cites.render(i) for i in c]; b.bullets(its); md.extend(f"- {i}" for i in its); md.append("")
            elif kind == "ol":
                its = [cites.render(i) for i in c]; b.numbered(its); md.extend(f"{n}. {i}" for n, i in enumerate(its, 1)); md.append("")
            elif kind == "fig":
                key, cap, _ = c; p = PKG_ROOT / "figures" / f"{FIGMAP[key]}.png"
                if not p.exists(): raise FileNotFoundError(p)
                capt = f"**Fig. {prefix}{fn[key]}** " + cites.render(resolve(cap, facts, access=access)); b.figure(p, capt); md.append(f"![Fig. {prefix}{fn[key]}](../figures/{FIGMAP[key]}.png)\n\n{capt}\n")
            elif kind == "tab":
                key, cap, note = c; p = PKG_ROOT / "tables" / f"{TABMAP[key]}.csv"
                if not p.exists(): raise FileNotFoundError(p)
                df = pd.read_csv(p, dtype=str, keep_default_na=False).map(lambda v: re.sub(r"(?<![\w.])-(?=\d)", "\u2212", v)); capt = f"**Table {prefix}{tn[key]}** " + cites.render(resolve(cap, facts, access=access))
                ncol = len(df.columns); w = [16.0 / ncol] * ncol
                b.table(df, capt, w, font_pt=7.5 if ncol > 6 else 8, note=cites.render(resolve(note, facts, access=access)) if note else None)
                md.append(capt + "\n\n" + df.to_markdown(index=False) + "\n" if hasattr(df, "to_markdown") and _has_tabulate() else capt + "\n\n" + _md_table(df) + "\n")
    # ---- back matter (declarations) and references
    for h, body in front.get("declarations", []):
        b.heading(h, 1 if h == "Declarations" else 2); body = cites.render(resolve(body, facts, access=access)); md.append(f"## {h}\n")
        for para in body.split("\n\n"): b.para(para); md.append(para + "\n")
    b.heading("References", 1); md.append("# References\n"); refs = cites.bibliography(); b.references(refs, 9)
    md.extend(f"{n}. {s}" for n, s in refs)
    assert cites.assert_all_known()
    b.save(out_docx); Path(out_md).write_text("\n".join(md)); return {"n_refs": len(refs), "figs": fn, "tabs": tn, "cited": cites.order}


def _has_tabulate():
    try:
        import tabulate  # noqa
        return True
    except Exception:
        return False


def _md_table(df):
    cols = list(df.columns); lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.values.tolist()]
    return "\n".join(lines)
