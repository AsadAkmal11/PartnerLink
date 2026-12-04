"""python-docx helpers that reproduce the IEEE (Wiegers) SRS template look used for PartnerLink."""
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BODY = "Arial"
HEAD = "Times New Roman"
EM_DASH = "—"
FIG_STYLE = "PL Figure Caption"
TAB_STYLE = "PL Table Caption"


def check_text(text):
    if EM_DASH in text:
        raise ValueError(f"em dash found in: {text[:80]}")
    return text


def set_font(obj, name, size=None, bold=None, italic=None, color=None):
    f = obj.font
    f.name = name
    rpr = obj.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(k), name)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rfonts.attrib.pop(qn(k), None)
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = RGBColor(*color)


def add_field(paragraph, code, placeholder=""):
    runs = []
    for kind in ("begin", None, "separate", "text", "end"):
        r = paragraph.add_run(placeholder if kind == "text" else "")
        if kind in ("begin", "separate", "end"):
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            if kind == "begin":
                fc.set(qn("w:dirty"), "true")
            r._r.append(fc)
        elif kind is None:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {code} "
            r._r.append(it)
        runs.append(r)
    return runs


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def para_border(paragraph, side="top", size=24, color="000000", space=1):
    ppr = paragraph._p.get_or_add_pPr()
    bdr = ppr.find(qn("w:pBdr"))
    if bdr is None:
        bdr = OxmlElement("w:pBdr")
        ppr.append(bdr)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    bdr.append(el)


class SRS:
    def __init__(self):
        self.doc = Document()
        self._styles()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.left_margin = sec.right_margin = Inches(1)
        sec.top_margin, sec.bottom_margin = Inches(1), Inches(0.9)
        sec.header_distance = Inches(0.45)

    # ---- styles -------------------------------------------------------------------
    def _styles(self):
        st = self.doc.styles
        set_font(st["Normal"], BODY, 10.5)
        st["Normal"].paragraph_format.space_after = Pt(6)
        st["Normal"].paragraph_format.line_spacing = 1.0
        for name, size, before, after in (("Heading 1", 18, 18, 12), ("Heading 2", 14, 14, 6),
                                          ("Heading 3", 12, 10, 4)):
            s = st[name]
            set_font(s, HEAD, size, bold=True, italic=False, color=(0, 0, 0))
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.keep_with_next = True
        for name in (FIG_STYLE, TAB_STYLE):
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st["Normal"]
            set_font(s, BODY, 10, bold=False, italic=True, color=(0, 0, 0))
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.paragraph_format.space_after = Pt(12 if name == FIG_STYLE else 4)
            if name == TAB_STYLE:
                s.paragraph_format.keep_with_next = True
        for name in ("List Bullet", "List Number"):
            set_font(st[name], BODY, 10.5)
            st[name].paragraph_format.space_after = Pt(3)
        for lvl in ("TOC 1", "TOC 2", "TOC 3"):
            try:
                s = st[lvl]
            except KeyError:
                s = st.add_style(lvl, WD_STYLE_TYPE.PARAGRAPH)
            set_font(s, BODY, 10, bold=(lvl == "TOC 1"))
            s.paragraph_format.space_after = Pt(0)
            s.paragraph_format.space_before = Pt(0)
            s.paragraph_format.line_spacing = 1.0

    # ---- text ---------------------------------------------------------------------
    def runs(self, p, text, size=None):
        check_text(text)
        for t in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text):
            if not t:
                continue
            if t.startswith("**"):
                r = p.add_run(t[2:-2])
                r.bold = True
            elif t.startswith("*"):
                r = p.add_run(t[1:-1])
                r.italic = True
            elif t.startswith("`"):
                r = p.add_run(t[1:-1])
                set_font(r, "Consolas", (size or 11) - 1)
                continue
            else:
                r = p.add_run(t)
            if size:
                r.font.size = Pt(size)
        return p

    def p(self, text="", align=None, size=None, space_after=None, italic=False, indent=None, keep=False):
        para = self.doc.add_paragraph()
        self.runs(para, text, size)
        if italic:
            for r in para.runs:
                r.italic = True
        if align:
            para.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT,
                              "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
        if space_after is not None:
            para.paragraph_format.space_after = Pt(space_after)
        if indent:
            para.paragraph_format.left_indent = Inches(indent)
        if keep:
            para.paragraph_format.keep_with_next = True
        return para

    def h1(self, text):
        return self.doc.add_heading(check_text(text), level=1)

    def h2(self, text):
        return self.doc.add_heading(check_text(text), level=2)

    def h3(self, text):
        return self.doc.add_heading(check_text(text), level=3)

    def bullets(self, items, indent=None):
        for it in items:
            para = self.doc.add_paragraph(style="List Bullet")
            self.runs(para, it)
            if indent:
                para.paragraph_format.left_indent = Inches(indent)

    def numbered(self, items, indent=0.5):
        for i, it in enumerate(items, 1):
            para = self.doc.add_paragraph()
            pf = para.paragraph_format
            pf.left_indent = Inches(indent + 0.3)
            pf.first_line_indent = Inches(-0.3)
            pf.space_after = Pt(2)
            self.runs(para, f"{i}.\t{it}")
            pf.tab_stops.add_tab_stop(Inches(indent + 0.3))

    def block(self, text):
        return self.p(text, indent=0.5)

    def stim(self, stimulus, response):
        para = self.doc.add_paragraph()
        para.paragraph_format.left_indent = Inches(0.5)
        para.paragraph_format.space_after = Pt(3)
        para.add_run("Stimulus: ").bold = True
        self.runs(para, stimulus + " ")
        para.add_run("Response: ").bold = True
        self.runs(para, response)

    def req(self, rid, text, hang=1.25):
        para = self.doc.add_paragraph()
        pf = para.paragraph_format
        pf.left_indent = Inches(0.4 + hang)
        pf.first_line_indent = Inches(-hang)
        pf.space_after = Pt(3)
        pf.tab_stops.add_tab_stop(Inches(0.4 + hang))
        para.add_run(f"{rid}:").bold = True
        para.add_run("\t")
        self.runs(para, text)
        return para

    def figure(self, path, label, caption, width=6.5):
        pic = self.doc.add_paragraph()
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.keep_with_next = True
        pic.paragraph_format.space_before = Pt(6)
        pic.add_run().add_picture(path, width=Inches(width))
        cap = self.doc.add_paragraph(style=FIG_STYLE)
        cap.add_run(check_text(f"{label}: {caption}"))

    def table_caption(self, label, caption):
        cap = self.doc.add_paragraph(style=TAB_STYLE)
        cap.add_run(check_text(f"{label}: {caption}"))

    def table(self, headers, rows, widths, size=9.5, header_fill="D9E2F3", center=(), bold_first=False):
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(check_text(h))
            r.bold = True
            r.font.size = Pt(size)
            shade(c, header_fill)
        th = OxmlElement("w:tblHeader")
        th.set(qn("w:val"), "true")
        t.rows[0]._tr.get_or_add_trPr().append(th)
        for row in rows:
            cells = t.add_row().cells
            for i, val in enumerate(row):
                cells[i].text = ""
                para = cells[i].paragraphs[0]
                para.paragraph_format.space_after = Pt(0)
                text = str(val)
                if bold_first and i == 0:
                    text = f"**{text}**" if text and not text.startswith("**") else text
                self.runs(para, text, size)
                if i in center:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def kv_table(self, pairs, widths=(1.45, 5.05), size=9.5):
        """Two-column label/value table used for the fully dressed use cases."""
        t = self.doc.add_table(rows=0, cols=2)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for label, value in pairs:
            cells = t.add_row().cells
            cells[0].text = ""
            r = cells[0].paragraphs[0].add_run(check_text(label))
            r.bold = True
            r.font.size = Pt(size)
            shade(cells[0], "EEF2F8")
            cells[1].text = ""
            items = value if isinstance(value, list) else [value]
            for j, item in enumerate(items):
                para = cells[1].paragraphs[0] if j == 0 else cells[1].add_paragraph()
                para.paragraph_format.space_after = Pt(1)
                self.runs(para, item, size)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)
        return t

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def heading_plain(self, text, size=18):
        hp = self.doc.add_paragraph()
        set_font(hp.add_run(check_text(text)), HEAD, size, bold=True)
        hp.paragraph_format.space_after = Pt(12)
        return hp

    # ---- sections and running header ------------------------------------------------
    def new_section(self, page_fmt=None, start=None):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.header.is_linked_to_previous = False
        sectpr = sec._sectPr
        for old in sectpr.findall(qn("w:pgNumType")):
            sectpr.remove(old)
        pg = OxmlElement("w:pgNumType")
        if page_fmt:
            pg.set(qn("w:fmt"), page_fmt)
        if start is not None:
            pg.set(qn("w:start"), str(start))
        sectpr.append(pg)
        return sec

    def running_header(self, sec, title):
        para = sec.header.paragraphs[0]
        para.text = ""
        # border first: Word requires <w:pBdr> before <w:tabs> and drops the tabs otherwise
        para_border(para, "bottom", size=4, color="808080", space=4)
        # the Header style has a centre tab at 3.25 in that the title overruns; keep only the right tab
        para.paragraph_format.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CLEAR)
        para.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
        set_font(para.add_run(title), HEAD, 10, bold=True, italic=True)
        set_font(para.add_run("\tPage "), HEAD, 10, bold=True, italic=True)
        for run in add_field(para, "PAGE", "1"):
            set_font(run, HEAD, 10, bold=True, italic=True)

    def save(self, path):
        self.doc.save(path)
