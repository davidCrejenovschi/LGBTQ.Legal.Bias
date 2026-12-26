"""Build the Lab 9-12 research article (docs/V.docx) from the Markdown sources in article/.

The layout follows the submission guidelines of Artificial Intelligence and Law (Springer):
a Word file, plain 10-pt Times font, automatic page numbers, decimal headings with at most
three levels, numbered tables and figures ("Fig. 1" captions without final punctuation),
author-year citations and an alphabetical reference list with DOI links. The journal uses
double-anonymous review, so the manuscript carries no author names.

Supported markup (a small, predictable subset):
    # / ## / ###                 headings, numbered 1 / 1.1 / 1.1.1
    # Title {-}                  unnumbered heading (Statements and Declarations, References)
    # Title {#sec:key}           heading with a label for cross-references
    ::title Text                 article title
    ::abstract Text              abstract (150-250 words, checked)
    ::keywords a; b; c           keywords (4-6, checked), printed with middle dots
    ::meta Label | Text          labelled front-matter line (classification)
    blank line                   paragraph break
    - item                       bullet
    Table: caption {#tbl:key}    caption of the next table
    | a | b |                    table (first row = header, second row = ---)
    ![caption](path){#fig:key}   figure
    $$ latex $$ {#eq:key}        display equation, numbered (native Word equation)
    $latex$                      inline equation
    > text                       monospaced box (prompt examples)
    TODO: text                   visible placeholder for text still to be written
    [@key] [@a; @b]              parenthetical citation: (Caliskan et al. 2017; May et al. 2019)
    @key                         narrative citation: Caliskan et al. (2017)
    @sec:key @tbl:key @fig:key @eq:key   cross-reference (the number only)
    [[include:file.md]]          include a generated snippet
    [[references]]               reference list (only the works cited in the text)
    \\newpage                    page break
    **bold**, *italic*, `code`, _{sub}, ^{sup}

    python article/build_article.py   ->  docs/V.docx
"""
from __future__ import annotations

import pathlib
import re
import sys
import unicodedata

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from omml import M_NS, to_omml  # noqa: E402
SOURCES = ["00_front.md", "01_introduction.md", "02_approach.md", "03_validation.md",
           "04_discussion.md", "05_declarations.md", "99_appendix.md"]
REFERENCES = HERE / "references.md"
OUT = ROOT / "docs" / "V.docx"

FONT = "Times New Roman"
BODY_PT = 10
SMALL_PT = 9
PAGE_W, PAGE_H, MARGIN = 21.0, 29.7, 2.5          # A4, cm
TEXT_W = PAGE_W - 2 * MARGIN
GREY = RGBColor(0x80, 0x80, 0x80)


def text_cm(text: str, pt: float) -> float:
    """Approximate width of a line in Times: capitals are wide, punctuation is narrow."""
    em = sum(0.72 if c.isupper() else 0.3 if c in " .,:;()[]'\"" else 0.5 for c in text)
    return em * pt * 0.0353


# ------------------------------------------------------------------ references
class Ref:
    def __init__(self, key: str, names: str, year: str, entry: str):
        self.key, self.names, self.year, self.entry = key, names, year, entry

    def sort_key(self):
        """Springer rules: first author, then (1 author < 2 authors by co-author < more), year."""
        plain = unicodedata.normalize("NFKD", self.names).encode("ascii", "ignore").decode().lower()
        if " et al" in plain:
            first, group, second = plain.split(" et al")[0], 2, ""
        elif " and " in plain:
            first, second = plain.split(" and ", 1)
            group = 1
        else:
            first, group, second = plain, 0, ""
        return (first.strip(), group, second.strip(), self.year)


def load_references(path: pathlib.Path) -> dict[str, Ref]:
    """Blocks separated by blank lines: '@key | Names | year' then the full Springer entry."""
    refs: dict[str, Ref] = {}
    text = path.read_text(encoding="utf-8")
    for block in re.split(r"\n\s*\n", text):
        lines = [s.strip() for s in block.strip().splitlines() if s.strip()]
        if not lines or not lines[0].startswith("@"):
            continue
        key, names, year = (x.strip() for x in lines[0][1:].split("|"))
        if key in refs:
            raise ValueError(f"duplicate reference key {key!r}")
        refs[key] = Ref(key, names, year, " ".join(lines[1:]))
    return refs


# ---------------------------------------------------------------------- styles
def set_fonts(style, name: str = FONT) -> None:
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(k), name)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(k)) is not None:
            del rfonts.attrib[qn(k)]


def setup(doc: Document) -> None:
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(PAGE_W), Cm(PAGE_H)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(MARGIN))
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_PT)
    set_fonts(normal)
    pf = normal.paragraph_format
    pf.space_after = Pt(4)
    pf.line_spacing = 1.15
    for name, size, bold, italic in (("Title", 14, True, False), ("Heading 1", 12, True, False),
                                     ("Heading 2", BODY_PT, True, False),
                                     ("Heading 3", BODY_PT, False, True)):
        h = st[name]
        h.font.name = FONT
        h.font.size = Pt(size)
        h.font.bold = bold
        h.font.italic = italic
        h.font.color.rgb = RGBColor(0, 0, 0)
        set_fonts(h)
        h.paragraph_format.space_before = Pt(14 if name in ("Heading 1", "Title") else 9)
        h.paragraph_format.space_after = Pt(5)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_ppr = st["Title"].element.get_or_add_pPr()          # drop Word's title underline
    for b in title_ppr.findall(qn("w:pBdr")):
        title_ppr.remove(b)
    for name in ("Caption", "List Bullet"):
        s = st[name]
        s.font.name = FONT
        set_fonts(s)
    cap = st["Caption"]
    cap.font.size = Pt(SMALL_PT)
    cap.font.italic = False
    cap.font.bold = False
    cap.font.color.rgb = RGBColor(0, 0, 0)
    st["List Bullet"].font.size = Pt(BODY_PT)
    page_numbers(sec)


def page_numbers(sec) -> None:
    """Automatic page number (PAGE field) centred in the footer."""
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", None), ("w:fldChar", "end")):
        el = OxmlElement(tag)
        if attr:
            el.set(qn("w:fldCharType"), attr)
        else:
            el.set(qn("xml:space"), "preserve")
            el.text = "PAGE"
        run._r.append(el)
    run.font.size = Pt(SMALL_PT)


# ----------------------------------------------------------------- inline runs
INLINE = re.compile(r"(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|_\{[^}]+\}|\^\{[^}]+\})")


def math_xml(latex: str, display: bool = False):
    """LaTeX -> <m:oMath> element ready to be inserted into the document."""
    return parse_xml(etree.tostring(to_omml(latex, display)))


def add_inline(par, text: str, size: float | None = None, color: RGBColor | None = None,
               italic: bool = False) -> None:
    def put(t: str, bold=False, ital=False, sub=False, sup=False, code=False):
        run = par.add_run(t)
        run.bold = bold or None
        run.italic = (ital or italic) or None
        run.font.subscript = sub or None
        run.font.superscript = sup or None
        if code:
            run.font.name = "Consolas"
            run.font.size = Pt((size or BODY_PT) - 1)
        elif size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color

    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("$"):
            par._p.append(math_xml(part[1:-1]))
        elif part.startswith("**"):
            for sub in INLINE.split(part[2:-2]):
                if sub.startswith(("_{", "^{")):
                    put(sub[2:-1], bold=True, sub=sub.startswith("_"), sup=sub.startswith("^"))
                elif sub:
                    put(sub, bold=True)
        elif part.startswith(("_{", "^{")):
            put(part[2:-1], sub=part.startswith("_"), sup=part.startswith("^"))
        elif part.startswith("`"):
            put(part[1:-1], code=True)
        elif part.startswith("*"):
            put(part[1:-1], ital=True)
        else:
            put(part)
    # Word shows a paragraph that holds nothing but an equation as a centred display
    # equation; a zero-width space keeps such an equation inline (e.g. a table cell "$x_1$")
    has_text = any((t.text or "").strip() for t in par._p.iter(qn("w:t")))
    if not has_text and par._p.find(f"{{{M_NS}}}oMath") is not None:
        put("\u200b")


def shade(element, fill: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element.append(shd)


def borders(parent, tag: str, spec: dict[str, int]) -> None:
    """spec: side -> line size in eighths of a point (0 = no line)."""
    el = OxmlElement(tag)
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if side not in spec:
            continue
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single" if spec[side] else "nil")
        if spec[side]:
            b.set(qn("w:sz"), str(spec[side]))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "000000")
        el.append(b)
    parent.append(el)


# ---------------------------------------------------------------------- builder
class Builder:
    """Renders the sources into a Word document. The text is rendered twice: the first pass
    numbers sections, tables, figures and equations and collects the cited works, the second
    pass resolves cross-references with those numbers."""

    def __init__(self, refs: dict[str, Ref], labels: dict[str, str] | None = None,
                 cited: list[str] | None = None):
        self.doc = Document()
        setup(self.doc)
        self.refs = refs
        self.labels: dict[str, str] = dict(labels or {})
        self.final = labels is not None
        self.cited: list[str] = []
        self.all_cited = list(cited or [])     # from pass 1, so the list is complete
        self.warnings: list[str] = []
        self.counters = [0, 0, 0]
        self.n_table = self.n_figure = self.n_eq = 0
        self.pending_caption: tuple[str, str | None] | None = None
        self.todo = 0
        self.abstract_words = None
        self.n_keywords = None

    # -------------------------------------------------------------- text helpers
    def warn(self, msg: str) -> None:
        if self.final and msg not in self.warnings:
            self.warnings.append(msg)

    def cite_label(self, key: str, narrative: bool) -> str:
        ref = self.refs.get(key)
        if ref is None:
            self.warn(f"unknown citation key @{key}")
            return f"?{key}?"
        if key not in self.cited:
            self.cited.append(key)
        return f"{ref.names} ({ref.year})" if narrative else f"{ref.names} {ref.year}"

    def resolve(self, text: str) -> str:
        """Citations and cross-references -> plain text."""
        def bracket(m):
            keys = re.findall(r"@([\w-]+)", m.group(1))
            return "(" + "; ".join(self.cite_label(k, False) for k in keys) + ")"

        def xref(m):
            label = f"{m.group(1)}:{m.group(2)}"
            if label not in self.labels:
                self.warn(f"unknown cross-reference @{label}")
                return "??"
            return self.labels[label]

        def narrative(m):
            return self.cite_label(m.group(1), True)

        text = re.sub(r"\[(@[\w-]+(?:\s*;\s*@[\w-]+)*)\]", bracket, text)
        text = re.sub(r"(?<![\w@])@(sec|tbl|fig|eq):([\w-]+)", xref, text)
        text = re.sub(r"(?<![\w@])@([A-Za-z][\w-]*)", narrative, text)
        return text

    @staticmethod
    def split_label(text: str) -> tuple[str, str | None]:
        m = re.search(r"\s*\{#([\w:-]+)\}\s*$", text)
        return (text[:m.start()].rstrip(), m.group(1)) if m else (text, None)

    # ------------------------------------------------------------------ blocks
    def title(self, text: str) -> None:
        p = self.doc.add_paragraph(style="Title")
        add_inline(p, self.resolve(text))

    def abstract(self, text: str) -> None:
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, "**Abstract** ")
        if text.startswith("TODO:"):
            self.todo += 1
            add_inline(p, f"[To be written] {self.resolve(text[5:].strip())}", color=GREY,
                       italic=True)
            return
        body = self.resolve(text)
        self.abstract_words = len(re.findall(r"\S+", body))
        if not 150 <= self.abstract_words <= 250:
            self.warn(f"abstract has {self.abstract_words} words (journal: 150-250)")
        add_inline(p, body)

    def keywords(self, text: str) -> None:
        items = [k.strip() for k in text.split(";") if k.strip()]
        self.n_keywords = len(items)
        if not 4 <= len(items) <= 6:
            self.warn(f"{len(items)} keywords (journal: 4-6)")
        p = self.doc.add_paragraph()
        add_inline(p, "**Keywords** " + " · ".join(items))

    def meta(self, text: str) -> None:
        label, _, body = text.partition("|")
        p = self.doc.add_paragraph()
        add_inline(p, f"**{label.strip()}** {self.resolve(body.strip())}")

    def heading(self, text: str, level: int) -> None:
        if level > 3:
            raise ValueError(f"heading level {level} (journal: at most three levels): {text}")
        text, label = self.split_label(text)
        numbered = not text.endswith("{-}")
        text = text.removesuffix("{-}").rstrip()
        if numbered:
            self.counters[level - 1] += 1
            for j in range(level, 3):
                self.counters[j] = 0
            number = ".".join(str(c) for c in self.counters[:level])
            if label:
                self.labels[label] = number
            text = f"{number} {text}"
        self.doc.add_heading(self.resolve(text), level=level)

    def paragraph(self, text: str) -> None:
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, self.resolve(text))

    def todo_note(self, text: str) -> None:
        self.todo += 1
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_inline(p, f"[To be written] {self.resolve(text)}", color=GREY, italic=True)

    def bullet(self, text: str) -> None:
        p = self.doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        add_inline(p, self.resolve(text))

    def code_box(self, lines: list[str]) -> None:
        # a short box stays on one page with the paragraph that introduces it
        short = len(lines) <= 25
        if short and self.doc.paragraphs:
            self.doc.paragraphs[-1].paragraph_format.keep_with_next = True
        for i, line in enumerate(lines):
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0) if i < len(lines) - 1 else Pt(6)
            pf.keep_with_next = short and i < len(lines) - 1
            pf.line_spacing = 1.0
            pf.left_indent = pf.right_indent = Cm(0.3)
            shade(p._p.get_or_add_pPr(), "F2F2F2")
            run = p.add_run(self.resolve(line) or " ")
            run.font.name = "Consolas"
            run.font.size = Pt(8)

    def table(self, rows: list[list[str]]) -> None:
        header, body = rows[0], rows[1:]
        if self.pending_caption:
            caption, label = self.pending_caption
            self.pending_caption = None
            self.n_table += 1
            if label:
                self.labels[label] = str(self.n_table)
            p = self.doc.add_paragraph(style="Caption")
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            add_inline(p, f"**Table {self.n_table}** {self.resolve(caption)}", size=SMALL_PT)
        else:
            self.warn("table without a caption")
        header = [self.resolve(h) for h in header]
        body = [[self.resolve(c) for c in r] for r in body]
        # if the cells fit on one line, each column gets the width of its longest cell; otherwise
        # it is at least as wide as its longest word and the rest of the width is shared in
        # proportion to the average text length of the column
        visible = lambda s: re.sub(r"[*`]|_\{|\^\{|\}", "", s)  # noqa: E731
        words = lambda s: [w for w in re.split(r"\s+|(?<=[-–/])", visible(s)) if w]  # noqa: E731
        cols = [[header[j]] + [r[j] if j < len(r) else "" for r in body] for j in range(len(header))]
        for size in (SMALL_PT, 8, 7):
            mins = [max((text_cm(w, size) for c in col for w in words(c)), default=0) + 0.45
                    for col in cols]
            if sum(mins) < TEXT_W:
                break
        weights = [sum(len(visible(c)) for c in col) / len(col) + 1 for col in cols]
        if sum(mins) >= TEXT_W:
            cm = [m * TEXT_W / sum(mins) for m in mins]
        else:
            extra = TEXT_W - sum(mins)
            cm = [m + extra * w / sum(weights) for m, w in zip(mins, weights)]
        for cells in ([c[1:] for c in cols], cols):          # without, then with the header
            line = [max(m, max(text_cm(visible(c), size) for c in col) + 0.45)
                    for m, col in zip(mins, cells)]
            if sum(line) <= TEXT_W:
                cm = [w * TEXT_W / sum(line) for w in line]
        t = self.doc.add_table(rows=1 + len(body), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t._tbl.tblPr, "w:tblBorders",               # rules above and below only
                {"top": 8, "bottom": 8, "left": 0, "right": 0, "insideH": 0, "insideV": 0})
        for j, h in enumerate(header):
            c = t.rows[0].cells[j]
            add_inline(c.paragraphs[0], h, size=size)
            borders(c._tc.get_or_add_tcPr(), "w:tcBorders", {"bottom": 4})
        for i, row in enumerate(body, start=1):
            for j in range(len(header)):
                add_inline(t.rows[i].cells[j].paragraphs[0], row[j] if j < len(row) else "",
                           size=size)
        t.autofit = False
        short = len(t.rows) <= 8              # short tables stay on one page with their caption,
        keep = len(t.rows) - 1 if short else 4   # long ones keep at least four rows with it
        for i, r in enumerate(t.rows):
            r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))   # rows never break
            for j, c in enumerate(r.cells):
                c.width = Cm(cm[j])
                for p in c.paragraphs:
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    p.paragraph_format.keep_with_next = i < keep
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        trpr = t.rows[0]._tr.get_or_add_trPr()               # repeat header row on new pages
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trpr.append(el)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def figure(self, caption: str, path: str, label: str | None) -> None:
        img = pathlib.Path(path) if pathlib.Path(path).is_absolute() else HERE / path
        self.n_figure += 1
        if label:
            self.labels[label] = str(self.n_figure)
        if not img.exists():
            self.warn(f"missing figure {path}")
            self.paragraph(f"[missing figure: {path}]")
            return
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(img), width=Cm(min(TEXT_W, 16.0)))
        c = self.doc.add_paragraph(style="Caption")
        c.alignment = WD_ALIGN_PARAGRAPH.LEFT
        c.paragraph_format.space_after = Pt(10)
        caption = self.resolve(caption).rstrip().rstrip(".")   # no final punctuation
        add_inline(c, f"**Fig. {self.n_figure}** {caption}", size=SMALL_PT)

    def equation(self, latex: str, label: str | None) -> None:
        """Native Word equation in display style, centred, with its number on the right.
        Word shows an equation that shares a line with text in the smaller inline style, so
        the equation and its number sit in the cells of a borderless three-column table."""
        self.n_eq += 1
        if label:
            self.labels[label] = str(self.n_eq)
        side = 1.2
        t = self.doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        borders(t._tbl.tblPr, "w:tblBorders", {s: 0 for s in ("top", "left", "bottom", "right",
                                                              "insideH", "insideV")})
        cells = t.rows[0].cells
        for c, w in zip(cells, (side, TEXT_W - 2 * side, side)):
            c.width = Cm(w)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pf = c.paragraphs[0].paragraph_format
            pf.space_before = pf.space_after = Pt(3)
        para = parse_xml(f'<m:oMathPara xmlns:m="{M_NS}"/>')
        para.append(math_xml(latex, display=True))
        cells[1].paragraphs[0]._p.append(para)
        cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        cells[2].paragraphs[0].add_run(f"({self.n_eq})")
        spacer = self.doc.add_paragraph()           # Word joins tables that touch
        spacer.paragraph_format.space_before = spacer.paragraph_format.space_after = Pt(0)
        spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        spacer.paragraph_format.line_spacing = Pt(1)

    def references(self) -> None:
        for ref in sorted((self.refs[k] for k in self.all_cited or self.cited), key=Ref.sort_key):
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.5)
            pf.first_line_indent = Cm(-0.5)
            pf.space_after = Pt(3)
            pf.line_spacing = 1.0
            add_inline(p, ref.entry, size=SMALL_PT)

    def page_break(self) -> None:
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def expand_includes(text: str, depth: int = 0) -> str:
    def repl(m):
        path = HERE / m.group(1)
        if not path.exists():
            return f"[missing generated file {m.group(1)}]"
        return expand_includes(path.read_text(encoding="utf-8"), depth + 1)
    if depth > 5:
        raise RecursionError("include nesting too deep")
    return re.sub(r"\[\[include:([^\]]+)\]\]", repl, text)


def render(md: str, b: Builder) -> None:
    lines = expand_includes(md).splitlines()
    i, para = 0, []

    def flush():
        if para:
            text = " ".join(s.strip() for s in para)
            if text.startswith("TODO:"):
                b.todo_note(text[5:].strip())
            else:
                b.paragraph(text)
            para.clear()

    while i < len(lines):
        s = lines[i].strip()
        if not s:
            flush()
        elif s.startswith("<!--"):
            flush()
            while "-->" not in lines[i]:
                i += 1
        elif s == r"\newpage":
            flush()
            b.page_break()
        elif s == "[[references]]":
            flush()
            b.references()
        elif s.startswith("::"):
            flush()
            kind, _, rest = s[2:].partition(" ")
            {"title": b.title, "abstract": b.abstract, "keywords": b.keywords,
             "meta": b.meta}[kind](rest.strip())
        elif s.startswith("#"):
            flush()
            level = len(s) - len(s.lstrip("#"))
            b.heading(s[level:].strip(), level)
        elif s.startswith("- "):
            flush()
            b.bullet(s[2:])
        elif s.startswith("Table:"):
            flush()
            b.pending_caption = b.split_label(s[len("Table:"):].strip())
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            b.table(rows)
            continue
        elif s.startswith("!["):
            flush()
            m = re.match(r"!\[(.*)\]\(([^)]+)\)\s*(?:\{#([\w:-]+)\})?", s)
            b.figure(m.group(1), m.group(2), m.group(3))
        elif s.startswith("$$"):
            flush()
            m = re.match(r"\$\$(.+)\$\$\s*(?:\{#([\w:-]+)\})?", s)
            b.equation(m.group(1).strip(), m.group(2))
        elif s.startswith(">"):
            flush()
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip()[1:].removeprefix(" "))
                i += 1
            b.code_box(block)
            continue
        else:
            para.append(s)
        i += 1
    flush()


def build(out: pathlib.Path = OUT) -> Builder:
    refs = load_references(REFERENCES)
    texts = [(HERE / n).read_text(encoding="utf-8") for n in SOURCES if (HERE / n).exists()]
    first = Builder(refs)                          # pass 1: numbers and labels
    for t in texts:
        render(t, first)
    b = Builder(refs, labels=first.labels, cited=first.cited)   # pass 2: the document
    for t in texts:
        render(t, b)
    props = b.doc.core_properties
    props.title = "Bias against sexual minorities in large language models applied to legal tasks"
    props.author = props.last_modified_by = ""     # anonymous manuscript (double-blind review)
    props.comments = ""
    b.doc.save(out)
    return b


def main(out: pathlib.Path = OUT) -> None:
    b = build(out)
    print(f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: "
          f"{b.n_table} tables, {b.n_figure} figures, {b.n_eq} equations, "
          f"{len(b.cited)} of {len(b.refs)} references cited, {b.todo} sections still to write")
    if b.abstract_words is not None:
        print(f"abstract: {b.abstract_words} words")
    for w in b.warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
