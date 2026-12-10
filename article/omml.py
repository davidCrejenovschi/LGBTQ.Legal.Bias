"""LaTeX -> native Word equations (Office Math, OMML), through MathML (latex2mathml).

Word stores equations as OMML. latex2mathml turns the LaTeX into MathML and the functions
below translate the MathML elements the article uses: identifiers, numbers, operators, text,
spaces, fractions, sub- and superscripts, roots, accents and bars, stretchy brackets and
n-ary operators such as sums, whose operand is the rest of the expression up to the next
relation sign. Anything else raises an error, so an unsupported construct is never dropped
silently.
"""
from __future__ import annotations

from latex2mathml.converter import convert
from lxml import etree

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
MML = "{http://www.w3.org/1998/Math/MathML}"
NARY = {"∑", "∏", "∫", "⋃", "⋂"}
RELATIONS = {"=", "<", ">", "≤", "≥", "≠", "≈", "≡", "∼", ",", ";"}
OPEN, CLOSE = {"(", "[", "{", "⟨"}, {")", "]", "}", "⟩"}
ACCENTS = {"^": "̂", "ˆ": "̂", "~": "̃", "˜": "̃", "˙": "̇",
           "¨": "̈", "→": "⃗", "̂": "̂", "̃": "̃"}
BARS = {"¯", "‾", "̅", "_", "―"}
SPACES = [(0.2, " "), (0.3, " "), (0.6, " "), (1.5, " "), (99, "  ")]


def m(tag: str, *children, **attrs) -> etree._Element:
    el = etree.Element(f"{{{M_NS}}}{tag}", nsmap={"m": M_NS, "w": W_NS})
    for k, v in attrs.items():
        el.set(f"{{{M_NS}}}{k}", str(v))
    for c in children:
        if c is not None:
            el.append(c)
    return el


def run(text: str, style: str | None = None) -> etree._Element:
    """One OMML run. style: None = math italic (single letters), 'p' = upright, 'b' = bold."""
    r = m("r")
    if style:
        r.append(m("rPr", m("sty", val=style)))
    t = m("t")
    t.text = text
    if text != text.strip():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


def text_of(el) -> str:
    return "".join(el.itertext())


def is_nary(el) -> bool:
    return el.tag == MML + "mo" and text_of(el).strip() in NARY


def container(tag: str, children) -> etree._Element:
    return m(tag, *children)


class Converter:
    def __init__(self, display: bool):
        self.display = display

    # a sequence of sibling MathML elements -> a list of OMML elements
    def seq(self, elements) -> list:
        out, i = [], 0
        elements = list(elements)
        while i < len(elements):
            el = elements[i]
            base = el[0] if el.tag in (MML + "msub", MML + "msup", MML + "msubsup",
                                       MML + "munder", MML + "mover",
                                       MML + "munderover") and len(el) else None
            if is_nary(el) or (base is not None and is_nary(base)):
                j, depth = i + 1, 0
                while j < len(elements):          # operand: up to the next relation at depth 0
                    t = text_of(elements[j]).strip() if elements[j].tag == MML + "mo" else None
                    if t in OPEN:
                        depth += 1
                    elif t in CLOSE:
                        depth -= 1
                    elif depth == 0 and (t in RELATIONS or elements[j].tag == MML + "mspace"):
                        break
                    j += 1
                out.append(self.nary(el, elements[i + 1:j]))
                i = j
                continue
            out.extend(self.node(el))
            i += 1
        return out

    def nary(self, el, operand) -> etree._Element:
        if is_nary(el):
            chr_, sub, sup = text_of(el).strip(), None, None
        else:
            chr_ = text_of(el[0]).strip()
            kind = el.tag.removeprefix(MML)
            sub = el[1] if kind in ("msub", "msubsup", "munder", "munderover") else None
            sup = el[-1] if kind in ("msup", "msubsup", "mover", "munderover") else None
        pr = m("naryPr", m("chr", val=chr_),
               m("limLoc", val="undOvr" if self.display and chr_ != "∫" else "subSup"))
        if sub is None:
            pr.append(m("subHide", val=1))
        if sup is None:
            pr.append(m("supHide", val=1))
        return m("nary", pr,
                 container("sub", self.node(sub) if sub is not None else []),
                 container("sup", self.node(sup) if sup is not None else []),
                 container("e", self.seq(operand)))

    def arg(self, el) -> list:
        return self.seq(el) if el.tag == MML + "mrow" else self.node(el)

    def node(self, el) -> list:
        tag = el.tag.removeprefix(MML)
        if tag in ("math", "mrow", "mstyle", "mpadded", "semantics"):
            if tag == "mrow" and len(el) >= 2 and el[0].get("fence") == "true" \
                    and el[-1].get("fence") == "true":            # \left( ... \right)
                return [m("d", m("dPr", m("begChr", val=text_of(el[0]).strip()),
                                 m("endChr", val=text_of(el[-1]).strip())),
                          container("e", self.seq(el[1:-1])))]
            return self.seq(el)
        if tag == "mi":
            t = text_of(el)
            variant = el.get("mathvariant")
            upright = variant == "normal" or len(t) > 1 or "Α" <= t <= "Ω"  # capital Greek
            style = "b" if variant == "bold" else "p" if upright else None
            return [run(t, style)]
        if tag == "mn":
            return [run(text_of(el), "b" if el.get("mathvariant") == "bold" else "p")]
        if tag == "mo":
            return [run(text_of(el), "p")]
        if tag == "mtext":
            return [run(text_of(el).replace(" ", " "), "p")]
        if tag == "mspace":
            width = float((el.get("width") or "0.3em").removesuffix("em") or 0.3)
            return [run(next(s for w, s in SPACES if width <= w), "p")] if width > 0 else []
        if tag == "mfrac":
            return [m("f", container("num", self.arg(el[0])), container("den", self.arg(el[1])))]
        if tag == "msqrt":
            return [m("rad", m("radPr", m("degHide", val=1)), m("deg"),
                      container("e", self.seq(el)))]
        if tag == "mroot":
            return [m("rad", container("deg", self.arg(el[1])), container("e", self.arg(el[0])))]
        if tag == "msub":
            return [m("sSub", container("e", self.arg(el[0])), container("sub", self.arg(el[1])))]
        if tag == "msup":
            return [m("sSup", container("e", self.arg(el[0])), container("sup", self.arg(el[1])))]
        if tag == "msubsup":
            return [m("sSubSup", container("e", self.arg(el[0])),
                      container("sub", self.arg(el[1])), container("sup", self.arg(el[2])))]
        if tag == "mover":
            mark = text_of(el[1]).strip()
            if mark in BARS:
                return [m("bar", m("barPr", m("pos", val="top")), container("e", self.arg(el[0])))]
            if mark in ACCENTS:
                return [m("acc", m("accPr", m("chr", val=ACCENTS[mark])),
                          container("e", self.arg(el[0])))]
            return [m("limUpp", container("e", self.arg(el[0])), container("lim", self.arg(el[1])))]
        if tag == "munder":
            return [m("limLow", container("e", self.arg(el[0])), container("lim", self.arg(el[1])))]
        if tag == "munderover":
            low = m("limLow", container("e", self.arg(el[0])), container("lim", self.arg(el[1])))
            return [m("limUpp", container("e", [low]), container("lim", self.arg(el[2])))]
        raise ValueError(f"unsupported MathML element <{tag}> in equation")


def to_omml(latex: str, display: bool = False) -> etree._Element:
    """LaTeX -> <m:oMath> element (a display equation when display is True)."""
    mathml = etree.fromstring(convert(latex).encode("utf-8"))
    return m("oMath", *Converter(display).node(mathml))
