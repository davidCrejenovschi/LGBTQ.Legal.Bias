"""Checks of the article builder: citations, cross-references and reference order."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_article", ROOT / "article" / "build_article.py")
ba = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ba)

REFS = {
    "a2017": ba.Ref("a2017", "Abbott", "2017", "Abbott J (2017) Single."),
    "ab2015": ba.Ref("ab2015", "Abbott and Becker", "2015", "Abbott J, Becker K (2015) Two."),
    "ax2010": ba.Ref("ax2010", "Abbott et al.", "2010", "Abbott J, Cole L, Dunn M (2010) Many."),
    "b2001": ba.Ref("b2001", "Becker", "2001", "Becker K (2001) Other."),
}


def two_pass(md: str) -> ba.Builder:
    first = ba.Builder(REFS)
    ba.render(md, first)
    b = ba.Builder(REFS, labels=first.labels, cited=first.cited)
    ba.render(md, b)
    return b


def test_citation_forms():
    b = ba.Builder(REFS, labels={})
    assert b.resolve("as shown [@a2017; @ab2015].") == "as shown (Abbott 2017; Abbott and Becker 2015)."
    assert b.resolve("@ax2010 found") == "Abbott et al. (2010) found"
    assert b.resolve("mail me at x@a2017") == "mail me at x@a2017"
    assert b.cited == ["a2017", "ab2015", "ax2010"]


def test_unknown_key_is_reported():
    b = ba.Builder(REFS, labels={})
    assert "?nope?" in b.resolve("[@nope]")
    assert any("nope" in w for w in b.warnings)


def test_reference_order_follows_springer_rules():
    # one author, then two authors, then more than two, each by year; then the next surname
    order = [r.key for r in sorted(REFS.values(), key=ba.Ref.sort_key)]
    assert order == ["a2017", "ab2015", "ax2010", "b2001"]


def test_cross_references_resolved_in_second_pass():
    md = ("See Sect. @sec:m and Table @tbl:t.\n\n# Intro\n\n# Method {#sec:m}\n\n## Part\n\n"
          "Table: Caption {#tbl:t}\n\n| x | y |\n|---|---|\n| 1 | 2 |\n\n# Refs {-}\n")
    b = two_pass(md)
    assert b.labels == {"sec:m": "2", "tbl:t": "1"}
    text = "\n".join(p.text for p in b.doc.paragraphs)
    assert "See Sect. 2 and Table 1." in text
    assert "2.1 Part" in text and "Refs" in text and "3 Refs" not in text
    assert not b.warnings


def test_short_cells_stay_on_one_line():
    cells = ["CRED", "man with husband (implied)"] + ["**−0.55** (<0.001)"] * 4
    b = two_pass("Table: Caption\n\n| Task | Variant | Llama | Qwen | GPT | Claude |\n|" + "---|" * 6
                 + "\n| " + " | ".join(cells) + " |\n")
    widths = [c.width.cm for c in b.doc.tables[0].rows[1].cells]
    margins = 0.38
    assert all(w >= ba.text_cm(c.replace("*", ""), ba.SMALL_PT) + margins for w, c in zip(widths, cells))
    assert sum(widths) == pytest.approx(ba.TEXT_W, abs=0.05)


def test_fourth_heading_level_rejected():
    with pytest.raises(ValueError):
        ba.render("#### Too deep\n", ba.Builder(REFS))


def test_abstract_and_keyword_limits():
    b = two_pass("::abstract " + "word " * 120 + "\n\n::keywords a; b; c\n")
    assert b.abstract_words == 120
    assert any("abstract" in w for w in b.warnings)
    assert any("keywords" in w for w in b.warnings)


def test_reference_database_is_valid():
    refs = ba.load_references(ba.REFERENCES)
    assert len(refs) >= 30
    for r in refs.values():
        assert r.entry.startswith(r.names.split()[0].split(",")[0]), r.key
        assert f"({r.year})" in r.entry, r.key


def test_latex_becomes_native_word_math():
    import omml   # loaded from article/ by the builder
    M = "{%s}" % omml.M_NS
    el = omml.to_omml(r"\frac{1}{n}\sum_{i=1}^{n} x_i = \bar{x}", display=True)
    assert el.tag == M + "oMath" and el.find(M + "f") is not None
    nary = el.find(f".//{M}nary")
    assert nary.find(f"{M}naryPr/{M}limLoc").get(M + "val") == "undOvr"
    assert "".join(nary.find(M + "e").itertext()) == "xi"          # operand stops at '='
    assert el.find(f".//{M}bar") is not None
    inner = omml.to_omml(r"\sum_s \mathbf{1}[a \neq b] = c").find(f".//{M}nary/{M}e")
    assert "≠" in "".join(inner.itertext())                          # brackets kept together
    with pytest.raises(ValueError, match="mtable"):
        omml.to_omml(r"\begin{matrix} a \end{matrix}")


def test_equations_are_numbered_and_inline_math_is_kept():
    b = two_pass("$$ a = b $$ {#eq:one}\n\n$$ c = d $$ {#eq:two}\n\nBy Eq. (@eq:two), $x_i$ holds.\n")
    assert b.n_eq == 2 and b.labels["eq:two"] == "2"
    body = b.doc.element.body
    assert len(body.findall(".//{%s}oMathPara" % ba.M_NS)) == 2
    last = b.doc.paragraphs[-1]
    assert "By Eq. (2)," in last.text
    assert last._p.find("{%s}oMath" % ba.M_NS) is not None
