# The Politics of an Ellipsis · working paper F.5

The anonymized review manuscript is f5/paper.pdf. The packet is for author review and analysis, not for uploading to the conference. It does not include any independent human judgments or the text of Anti-Tech chapter 6. The first new run was specified after inspecting the previous pilot and a further web witness. A second run followed the first results. The local design digests document versions, not third-party preregistration. Neither run is a held-out validation.

## Check the archived evidence

From the root of this folder run the following with Python 3.10+ and assertions enabled.

    python3 check_f5.py
    python3 check_f5.py --pdf

The first command uses the standard library. The second adds PyMuPDF (import pymupdf). The checks reconstruct new decisions and compare manuscript cells, selected earlier results, the run/marker tables, and cited keys. A key check does not verify that a citation warrants a historical claim. See historical-record-KO.csv for a bilingual-source reading guide, open questions and distinctions between attribution and endorsement. Those entries are provisional interpretations for author review, never gold labels. The original web quotations and model weights are excluded.

To compile from f5 use tectonic paper.tex or an ACL-compatible LaTeX environment with BibTeX. The original build used Tectonic. Keep the final figure ellipsis.pdf in that directory. Source edits can change pagination.

## Manuscript map

* Sections 2 and 3 use the cited primary sources. All ranges are zero-based and end-exclusive after Unicode NFKC, lowercasing and ASCII alphanumeric tokenization. The opening 98 normalized words of paragraph 174 agree across the two references. See revision/ellipsis_history.py and revision/results/ellipsis_{matches,references,rates}.csv. The figure is for the newspaper comparison.
* Table 1 uses revision/screen and revision/contrasts.py, together with results/quotation_regions.csv. The 46 source windows came from 34 URLs. The post hoc common-clause subset is in results/focus_screen.csv. P31 was revisited separately within the 34 leads. Its two uses represent a single document. The literal text of the date is not independently authenticated.
* Table 2 and section 4 use revision/scope_audit.py and focus.py. See results/focus_witness.csv and the witness rows of focus_summary.csv. Paragraph indices use BeautifulSoup p tags starting at zero. The second model input omits an unrelated first sentence and ends before the final question about necessity. The prose interpretation also considers that final question. The artificial moved version relocates the closing quotation mark, holding normalized tokens fixed.
* Tables 3 to 5 use focus.py, focus_score.py and results/focus_*. The timing T and broad relation R are carried over. Q is literal quote location, O is initial acquisition of authority over systems, I is increased control of people and W is the reason people might be considered a burden. This W is local to F.5. See focus.asks for exact wording. The letters D, J, N, E and A name variants of one course extract. See ellipsis.py for the baseline, focus.py for N. Only A is the actual course extract. The earlier 7/12 sensitivity check uses contrasts.py with the boundary and ellipsis tables. The historical readings have no mechanical accuracy labels for political meaning.
* Table 6 uses placement.py and position_score.py with results/position_*. The 42 controls come from a single syntactic template and six orders of the sentences. The simple localizer in check_f5.py was written after seeing the results. It uses the closed vocabulary of the artificial controls only.
* Scores s0, s1, s2 are semantic logits remapped from A/B/C in each answer order. 0, 1 and 2 follow the options in focus.py and ellipsis.py. A question mark denotes no unique choice. Six answer permutations yield one mean-logit decision, with four first-place votes as sensitivity analysis. A reported six on a historical passage crosses three models and two question wordings. These are repeated probes. The two new batches have 828 + 504 decisions and 4,968 + 3,024 scored prompts respectively. Baseline score files are distinct from new judgments.

## Optional checks with independently obtained material

    python3 check_f5.py --source --pdf

This adds beautifulsoup4 and requires matching editions in private/sources. Use Post172.txt for the newspaper paragraphs 172 to 177, OpenLearn.txt for the course extract alone, Joy.html for the Wired page, heal2003.html for the specific Hypermedia version identified in revision/focus.py and quotations/P01_1.txt, quotations/P10_2.txt, quotations/P28_1.txt, quotations/P29_1.txt for the four marked windows. Consult the bibliography, revision/screen/new_leads.csv and window_register.csv. The first Joy row in study/history/results/pages.csv is used. Scraping a changed page cannot guarantee byte-identical reproduction. This check is distinct from the portable score audit. Never share private sources with a review submission.

## Optional offline inference

The model-specific JSON metadata in revision/results/focus_*.json and position_*.json give the exact Hugging Face IDs, revisions and versions. Original hardware was an NVIDIA L40, BF16, PyTorch 2.8.0+cu128 and Transformers 4.57.3. In a disposable copy, set CHECKPOINT_PARENT to an absolute directory containing models/qwen, models/phi and models/olmo with the local checkpoints. Each needs hf_info.json with keys id and sha from the corresponding model and revision fields. Install the matching libraries and NumPy. The first batch also needs the source files above. Inference skips runs whose metadata JSON exists. Move the six focus and position model JSON files out of that copy before re-running. Retain baseline gap metadata.

    python3 revision/focus.py --run
    python3 revision/placement.py --run
    python3 revision/focus_score.py --source --write
    python3 revision/position_score.py --write
    python3 check_f5.py --source --pdf

Exact numerical agreement on other hardware is not guaranteed. Some support modules also contain historical procedures outside the F.5 checks. The packet intentionally does not repackage all earlier projects. See SHA256SUMS for packet integrity. AI assistance is disclosed in the manuscript. No submission is implied.

