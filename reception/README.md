# Where the Quotation Ends

An exploratory study of delegation and freedom in six readings of the Unabomber manifesto. Working paper E, 14 December 2026.

[Article](article/paper.pdf) · [Korean notes](Interpretation.ko.md) · [Document manifest](sources.csv) · [Original plan for this analysis](design.md) · [Follow-up decision](probe-plan.md)

This directory is a separate research study. The earlier speaker and authority grids are preserved in the parent repository for provenance. E does not rely on their measured effects. The numerical material came from local inference. Historical interpretations, the manuscript and its references require author review. No independent reading, unseen validation or publication is claimed.

## Numerical check

From the checkout or extracted study root, on Python 3.12, run the following. It uses only the standard library unless you request PDF verification. It checks the stored scores, membership of all conditions, exact model revisions against earlier runs, totals, generated table rows, citations and the two blank forms.

    python reception/check.py
    python reception/check.py --pdf

The second command needs PyMuPDF. The checks cannot establish that a quotation was transcribed correctly without access to the article itself. Open the sources in sources.csv and compare the positions in blocks.csv. HTML offsets count p tags from zero with BeautifulSoup's html.parser. Data were inspected before selecting the set. The starting media cases were found with combinations of the author and work names, AI, machines, Netflix, Janus Metz, Kurzweil and Joy. Later searches used distinctive wording about machine decision making and dependence. They identify candidates, not a population. Only the 2016 published version of Millar and Kerr supplies evidence in the study.

### File guide

- coverage.csv summarizes the six quotations and four checks. The A column tests the long wording only. The reading field distinguishes 11 (L), 00 (S) and an unmatched dash. Preserve leading zeros in spreadsheet imports. The 173 coordinates count tokens from zero. The section number is excluded. The right endpoint is open.
- runs.csv contains matching blocks, including singletons. Figure 1 displays only runs of three or more tokens. blocks.csv separately records exact starts for each unit and coverage under an eight-token threshold. A match licenses no automatic conclusion about a writer’s evaluation.
- context.csv and scope-check.csv track names, the alternative spelling of the welfare clause and the option passage. Context windows use the archived page in HTML and the relevant single page in the academic PDFs. PDF footnotes and page extraction order complicate interpretation. Full matching of P differs from matching its final 33 tokens. UCD has the singular at position 232, which defeats exact D.
- cases.csv records textual identities and masks. scores.csv gives per-prompt accuracy counts, sensitivity, specificity, ties and strict changes. predictions.csv and errors.csv show individual answers and error direction. All judgments are repeated observations. The saved margins give the yes-oriented logit differences after each letter assignment.
- probe-summary.csv and probe-detail.csv record the exploratory follow-up. The 4 bits are B, capacity, effective control and D in that order. Each of the 3 models gives 2 × 128 responses. The primary experiment gives 2 × 22 × 3 per model. Thus there are 1,164 letter-order-averaged scores, each based on two input orders.

### Rebuild using local primary sources

This step is optional. Study inputs are excluded. Use authorized snapshots at the hashes in sources.csv, with HTML files named by id under private/sources and PDF files named UCD.pdf, hex.pdf, MK.pdf and WIREDcopy.pdf. Use beautifulsoup4 4.15.0 and PyMuPDF. Changes to online pages can break the extraction. Preserve edition discrepancies. Regeneration overwrites results, so work on a separate copy.

    python reception/collate.py
    python reception/sensitivity.py --local

To rerun models, use PyTorch 2.8.0, Transformers 4.57.3 and local BF16-capable hardware. CHECKPOINT_PARENT should contain models/qwen, models/phi and models/olmo with model snapshots and hf_info.json as recorded by the original study. The keys denote Qwen3-4B-Instruct-2507, Phi-4-mini-instruct and OLMo-3-7B-Instruct. GPU and batching changes can affect near ties. No commercial API is called.

    python reception/infer.py
    python reception/probe.py
    python reception/sensitivity.py
    python reception/tables.py
    python reception/figure.py

The chart needs Matplotlib 3.10.9. The paper includes the two table fragments inline, checked against cuts.tex and cue.tex. If the results change, update the article and review its claims before rebuilding it. The original used the ACL review style, Tectonic 0.17.0 and its TeX resources.

    (cd reception/article && tectonic --keep-logs --keep-intermediates paper.tex)

## Reader protocol

Distribute one of [Reader A](Reader-A.html) and [Reader B](Reader-B.html) to each independent reader. Do not provide the repository, proposed answers or manuscript beforehand. They inspect the same six documents in reverse orders. The source names remain visible. The interface separates a first reading of the receiving text from a source comparison. It cannot enforce independence or prove that earlier judgments were never changed. The stage-one file should be kept separately. Reviewers who saw hypotheses should disclose that fact to the study lead.

Save JSON privately. Use the checker only on two final exports with the expected identities. It prints descriptive counts and disagreements. Review evidence spans manually before reconciliation. No files should be shared in an issue or committed.

    python reception/compare.py private/A.json private/B.json
    python reception/reading.py
    python reception/test_reader.py

The last command uses Playwright Python and Chromium with temporary inputs. The blank forms and automated tests contain no reader judgments.
