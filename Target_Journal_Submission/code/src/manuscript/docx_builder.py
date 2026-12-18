"""Minimal, dependency-light DOCX writer (python-docx) for the journal manuscript and the cover letter.

Inline markup: **bold**  *italic*  ^superscript^  ~subscript~ .  Tables come from pandas DataFrames, figures from PNG files.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~)")


def _set_font(run, size=None, bold=None, italic=None, color=None, font=FONT):
    run.font.name = font; run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)


def _field(paragraph, instr, size=9):
    r = paragraph.add_run(); _set_font(r, size)
    for t, txt in (("begin", None), (None, instr), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)


class DocBuilder:
    def __init__(self, body_pt=11, line_spacing=1.5, margins_cm=2.5, line_numbers=False, header_text=None):
        self.d = Document(); self.body_pt = body_pt; self.ls = line_spacing
        sec = self.d.sections[0]; sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(margins_cm)
        st = self.d.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(body_pt); st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = line_spacing
        for name, size, before in (("Heading 1", 14, 14), ("Heading 2", 12, 10), ("Heading 3", 11, 8)):
            h = self.d.styles[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.italic = (name == "Heading 3")
            h.font.color.rgb = RGBColor(0, 0, 0); h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT); h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
            h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(4); h.paragraph_format.keep_with_next = True; h.paragraph_format.line_spacing = 1.15
        if line_numbers:
            ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); sec._sectPr.append(ln)
        fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; _field(fp, "PAGE")
        if header_text:
            hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT; r = hp.add_run(header_text); _set_font(r, 8, color="666666")

    # -------------------------------------------------------------------------------------------- text
    def _runs(self, p, text, size=None, base_bold=None, base_italic=None):
        text = re.sub(r"ARS\^val(?!\^)", "ARS^val^", text)
        text = text.replace("`", "")                                 # file and command names are written in code quotes in the sources      # table headers and cells write the superscript with a single caret
        for tok in TOKEN.split(text):
            if not tok: continue
            r = None
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4: self._runs(p, tok[2:-2], size, True, base_italic)      # nested ^sup^ / ~sub~ inside bold
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2: self._runs(p, tok[1:-1], size, base_bold, True)         # nested ^sup^ / ~sub~ inside italics
            elif tok.startswith("^") and tok.endswith("^") and len(tok) > 2: r = p.add_run(tok[1:-1]); _set_font(r, size, base_bold, base_italic); r.font.superscript = True
            elif tok.startswith("~") and tok.endswith("~") and len(tok) > 2: r = p.add_run(tok[1:-1]); _set_font(r, size, base_bold, base_italic); r.font.subscript = True
            else: r = p.add_run(tok); _set_font(r, size, base_bold, base_italic)

    def title(self, text, size=16):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.line_spacing = 1.15; p.paragraph_format.space_after = Pt(8)
        self._runs(p, text, size, True); return p

    def center(self, text, size=None, italic=False, space_after=4):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.line_spacing = 1.15; p.paragraph_format.space_after = Pt(space_after)
        self._runs(p, text, size or self.body_pt, None, italic or None); return p

    def heading(self, text, level=1):
        return self.d.add_heading(text, level=level)

    def para(self, text, justify=True, size=None, indent_first=False, spacing=None, keep_next=False):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
        if spacing: p.paragraph_format.line_spacing = spacing
        if indent_first: p.paragraph_format.first_line_indent = Cm(0.75)
        p.paragraph_format.keep_with_next = keep_next
        self._runs(p, text, size); return p

    def bullets(self, items, size=None):
        for it in items:
            p = self.d.add_paragraph(style="List Bullet"); p.paragraph_format.line_spacing = self.ls; self._runs(p, it, size)

    def numbered(self, items, size=None):
        for it in items:
            p = self.d.add_paragraph(style="List Number"); p.paragraph_format.line_spacing = self.ls; self._runs(p, it, size)

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # -------------------------------------------------------------------------------------------- tables / figures
    def table(self, df, caption, col_widths_cm=None, font_pt=8, note=None, header_fill="E8EEF7"):
        cp = self.d.add_paragraph(); cp.paragraph_format.keep_with_next = True; cp.paragraph_format.line_spacing = 1.15; cp.paragraph_format.space_before = Pt(8)
        self._runs(cp, caption, 9.5)
        t = self.d.add_table(rows=1, cols=len(df.columns)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        for j, c in enumerate(df.columns):
            cell = t.rows[0].cells[j]; cell.text = ""; p = cell.paragraphs[0]; p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
            self._runs(p, str(c), font_pt, True)
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), header_fill); cell._tc.get_or_add_tcPr().append(sh)
        trpr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trpr.append(th)
        for _, row in df.iterrows():
            cells = t.add_row().cells
            for j, v in enumerate(row.to_list()):
                cells[j].text = ""; p = cells[j].paragraphs[0]; p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
                self._runs(p, "" if (isinstance(v, float) and v != v) else str(v), font_pt)
        if col_widths_cm:
            for row in t.rows:
                for j, w in enumerate(col_widths_cm): row.cells[j].width = Cm(w)
        if note:
            np_ = self.d.add_paragraph(); np_.paragraph_format.line_spacing = 1.0; np_.paragraph_format.space_after = Pt(8); self._runs(np_, note, 8)
        else:
            self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def figure(self, path, caption, width_cm=15.5):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; c.paragraph_format.line_spacing = 1.15; c.paragraph_format.space_after = Pt(10); self._runs(c, caption, 9.5)

    def references(self, items, size=9):
        for n, s in items:
            p = self.d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9); p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_after = Pt(2); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            self._runs(p, f"{n}.\t{s}", size)

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True); self.d.save(str(path))
