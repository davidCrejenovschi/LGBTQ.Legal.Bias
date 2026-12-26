\newpage

# Appendix: choice of journal (not part of the manuscript) {-}

The article is prepared for *Artificial Intelligence and Law* (Springer), the journal associated with the International Association for Artificial Intelligence and Law. It was chosen for three reasons.

- **Standing.** It is the reference journal of the AI and law research community, with a Journal Impact Factor of 5.3 and a five-year Impact Factor of 4.8 (2025, as listed on the journal page).
- **Scope.** Its aims and scope include evaluation and auditing techniques for legal AI systems and AI support for judicial decision-making, and ask for empirical contributions based on statistical inference rather than descriptive metrics. The article audits language models in three criminal-law decisions with paired statistical tests, so it falls directly within this scope. The journal also publishes work close to this article, for example a test of gender bias in the sentences proposed by six AI models [@lam2026].
- **Audience.** Journals such as *Computational Linguistics* or *Transactions of the ACL* would judge mainly the language-processing method. The people who decide whether language models may support courts, a high-risk use under the EU AI Act, read *Artificial Intelligence and Law*.

Table: How the manuscript follows the author guidelines of the journal.

| Requirement of the journal | In this manuscript |
|---|---|
| Word (.docx) or LaTeX file | Word file generated from the Markdown sources by `article/build_article.py` |
| Plain font, e.g. 10-point Times Roman; automatic page numbers | Times New Roman, 10 pt; page number field in the footer |
| Decimal headings, at most three levels | 1, 1.1, 1.1.1; the builder rejects a fourth level |
| Double-anonymous review: no names or identifying details | no author block, empty document metadata, repository link withheld |
| Abstract of 150–250 words without undefined abbreviations; 4–6 keywords | both counts checked by the builder; 6 keywords |
| Citations by name and year; alphabetical list of the cited works only, with full DOI links | citations resolved by the builder from `article/references.md` |
| Tables and figures numbered with Arabic numerals; captions "Fig. 1" without final punctuation | numbered and formatted by the builder |
| Equations written with the equation editor | native Word equations, converted by the builder from LaTeX |
| Abbreviations defined at first mention; footnotes instead of endnotes | followed in the text; no endnotes |
| "Statements and Declarations" (competing interests, funding); data availability statement | section before the references |
| Use of language models documented in the methods | models and settings described in Sect. @sec:validation |

# Appendix: development history (not part of the manuscript) {-}

The code, the raw answers of every model and the article are kept in one Git repository. Table @tbl:git lists its commits. One command, `python reproduce.py`, rebuilds the results, the tables, the figures and this document from the saved answers.

[[include:generated/git_log.md]]
