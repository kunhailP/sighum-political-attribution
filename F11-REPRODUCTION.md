# Reproducing F.11

The starting point is the existing F.6 research branch at commit `48bc177affbc81576ca2e56695fe092e2099ec01`. The file SHA256SUMS contains the original 183 digests. The second manifest covers this revision and its additional dependencies. Run all checks in the root. Use Python 3.10 or later. None of the following commands runs a model.

    sha256sum -c --quiet SHA256SUMS
    sha256sum -c --quiet SHA256SUMS-F11
    python3 check_f6.py
    python3 check_f11.py
    python3 check_f11.py --pdf

PyMuPDF is optional for the first four commands and required for the last. A new build may change PDF metadata and checksums. Rebuild in a copy, using `python3 f11/figures.py` if regenerating the vector figures and `cd f11 && tectonic paper.tex` to typeset. The existing figure PDFs require no Python for typesetting.

## How to read the results

Each model receives both formulations. For each formulation all six permutations of the same three answer choices are scored. The archived logits are in semantic order. A passage hash should match across paired formulations, whereas the full prompt hashes normally differ. The five batches include repeated inputs, totaling 42,912 scored rows and 7,152 decisions. See [the original protocols](F6-REPRODUCTION.md) for model and data reconstruction details, including the distinct earlier pilot.

* F6_score_audit.py checks the manifest, each six-order group and cross-model input hashes. F8_analysis.py checks the score-based ranking, which assumes at most one cause. F8-records.csv and F8-passages.csv are the corresponding per-case exports. F9-witnesses.csv and F9-117-alignment.csv locate the version differences. The experiment on paragraph 117 used the newspaper.
* F10-wording.csv contains 27 matched pairs for Table 3. E means exclusive control, Alt means other arrangements possible and U means unspecified. A question mark indicates an unresolved choice. The stricter rule has 17 jointly resolved pairs, among which four select E under A and thirteen under B. In the full 27 pairs the unpaired totals for that rule are four and nineteen.
* F11-order.csv reports arithmetic mean logits, the four-win rule, the mean of conditional three-option softmax probabilities and every single option order. The order code names the semantic option placed at A, B and C, in sequence. For HEAL, 0 means asks, 1 reports agreement and 2 unspecified. Order 102 consequently puts reports first. The first four columns after rule describe the actual question. The edited_report column counts recognition of the constructed report. The exclusivity columns describe the nine-passage experiment and its paragraph 117 subset. The last three counts refer to the constructed single-reason records, with 1,152 true links and 1,152 four-answer sets.
* F11-pairs.csv controls different things in the two rows for each rule. Fixing a passage compares two off-target questions on exactly the same text. Fixing a query moves the same reason across two sentences while keeping actor, sentence order, model, wording and queried event fixed. The two designs use the same observations. Both compare one event sharing only the object and one sharing only the change. Both/neither describe selection of the stated reason on the two candidates. Ties never count as selecting a reason.
* The F.11 code checks all five tables, sensitivity outputs and both pairing directions. The PDF mode additionally checks figure placement, citation-link count, embedded fonts and common identity markers. This does not certify anonymity, establish bibliographic truth or validate historical readings.

## What changed during review

The F.10 draft described the fixed-query comparison as a within-passage comparison. Section 5.4 now reports both. Section 4.3 now distinguishes the actual extent of the follow-up probes from the extended window in the initial run. It separates aggregated decisions from individual option orders. All added diagnostic comparisons are post hoc. No new GPU inference, independent annotations or held-out documents have been added.

The counterexample in Section 6 is [Mihai I. Spariosu, Remapping Knowledge (2006), printed p. 112](https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/80/55/2020718055/2020718055.pdf#page=132). It is P32_1 in the existing 46-extract screen. The exact blocks in [the run table](revision/screen/window_runs.csv) include paragraph 173 positions [187,250) and paragraph 174 positions [41,63). This case falls outside the 19-token labor subset and was revisited after analysis. Its historical interpretation has no independent label. The original screen records only the citation and text matches.

The blank review template is historical. The completed author sheet, local source transcriptions and reviewer identities are excluded. The review-mode paper has an AI assistance statement. Authorial approval is a separate step.
