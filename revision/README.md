# The Politics of an Ellipsis

[Anonymous manuscript](article/paper.pdf) · [One-page overview](Overview.pdf) · [한국어 대화형 검토서](Review.html) · [Author worksheet](author-check.csv)

F.4, 14 December 2026. This AI-assisted research draft examines reception of a public political text. All historical readings are interpretations offered for author review. There are no human annotations or estimates of inter-reader agreement. Some linked documents discuss harm. Do not circulate the review guide or hypotheses to prospective independent readers.

## Reproduce the results

Use Python 3.10 or newer at the root of a writable copy. The first command needs only the standard library. It reads stored logits, input hashes and match coordinates, checks the generated controls, recomputes derived tables and compares them with the archived values. The PDF check additionally needs PyMuPDF. Neither step downloads sources or requires an accelerator. Do not use Python's -O flag, which disables assertions.

```bash
python revision/check.py
python revision/check.py --pdf
cd revision/article
tectonic paper.tex
```

The PDF uses the ACL review style. There are eight pages of body text including ethics, limitations and disclosure, then two pages with 38 cited works. Run `python revision/ellipsis_figure.py` and `python revision/overview.py` with matplotlib to rebuild Figure 1 and the separate overview. The earlier figure.py reconstructs the F.2 chart.

## F.4 changes

The shared-clause comparison, citizen cross-tabulation and A/E pairing are exploratory analyses devised after inspection of the historical material and scores. The two added questions were already part of the F.3 follow-up. No model was run again for this revision. Only the comparison of wordings uses the four-question follow-up. The citizen intervention uses the initial two wordings. The policy experiment remains available for replication outside the paper.

[contrasts.py](contrasts.py) checks the new comparisons. [The reference log](source-audit.csv) records the scope of the bibliographic checks. [The author worksheet](author-check.csv) remains blank by design. The new quotations have a separate [local source check](screen/README.md).

## Source audit

The supplied research note identified the ellipsis and proposed length-matched interventions. The quoted material was re-examined at [OpenLearn 4](https://www.open.edu/openlearn/mod/oucontent/view.php?id=96151&section=4), [4.1](https://www.open.edu/openlearn/mod/oucontent/view.php?id=96151&section=4.1) and [4.2](https://www.open.edu/openlearn/mod/oucontent/view.php?id=96151&section=4.2). [Course metadata](https://www.open.edu/openlearn/digital-computing/digital-thinking-tools-better-decision-making) give 18 July 2019 and a 27 April 2020 update. The course text comes from the rendered web page. We have no frozen HTML for this additional page.

The 134-token quotation alone is the measured object. It credits [Joy, 2000](https://www.wired.com/2000/04/joy-2/). His main text and note 1 establish the connection to Kurzweil. The ordered match count against Joy is 130. Against the [1995 newspaper](https://www.washingtonpost.com/archive/politics/1995/09/19/industrial-society-and-its-future-part-7-of-10/6fef6e18-5a7d-401b-bfac-410749b75b9e/) the count is 133. Both lose the identical stretch of 78 source tokens. The 99.25% figure measures the quotation against the newspaper. It cannot establish which copy the editors consulted. The standalone OpenLearn example is outside the original ten-page count.

An unpaginated search snippet was reported in [Google Books](https://books.google.com/books?id=SPPvEQAAQBAJ) about Joy encountering the work via Kurzweil. We could not locate that snippet independently by page or chapter. The [contents](https://www.degruyterbrill.com/document/doi/10.1515/9781501790997-toc/html) give a chapter on popular reception. [Chapter 6](https://doi.org/10.1515/9781501790997-010) spans pp. 121–148, and its full text remains unread. No quotation or research gap is attributed to it. The status in the earlier Fleming worksheet is unchanged. This study requires no assertion of priority.

## Table and data guide

| Result | Public files in results | Interpretation |
|---|---|---|
| Figure 1 | ellipsis_matches.csv, ellipsis_references.csv, ellipsis_rates.csv | Matching blocks and two denominators. Post starts at §173 position zero, Joy at paragraph 172 in his quotation. All offsets start at zero, ends exclusive. |
| Table 1 | quotation_screen.csv, quotation_regions.csv | [Selection procedure](screen/README.md). Three focal quotations and one duplicate. Offsets are relative to paragraph 174. |
| Table 2 | ellipsis_pages.csv, ellipsis_counts.csv | Union of positions in the earlier run index by document, source paragraph and minimum length. This calculation is separate from the course alignment. |
| Table 3 | ellipsis_edits.csv, ellipsis_answers.csv, ellipsis_changes.csv | Filter course, mean, pool. Each H/S/V/T column counts option 0. R reports 0 and 1. Zero affirmative answers can combine denial and silence. |
| Table 4 | boundary_votes.csv, boundary_trials.csv, boundary_summary.csv, boundary_repeat.csv | Filter mean, pool, style0–3. Flip requires alternative on the alternative edit and consequence on the consequence edit. Fixed means the same resolved answer on both, including unspecified. |
| Table 5 | ellipsis_metrics.csv | Filter mean, pool, gold0–2 and all. The target is mechanical only for the constructed passages. |
| Table 4, right | restoration_pairs.csv, restoration_summary.csv | Pair A and E within the follow-up batch. The first two groups of rows use mean and four-vote scoring. The six permutations are diagnostic. |
| Earlier policies, archived separately | ellipsis_policy.csv, interfaces.csv, pairs.csv | Use swapped, with reviewer naming the adviser first. Rates exclude ties. Fair totals split each tie equally. For Qwen 30/576 and 541.5/576 yield 5.2% and 94.0%. |
| Individual choices | ellipsis_votes.csv, ellipsis_decisions.csv, gap_*.csv, boundary_*.csv | Original scores, question-specific decisions and per-batch hardware metadata. All generated historical labels use a dash rather than a gold judgment. |

[cue_check.py](cue_check.py) adds a post hoc lexical reference using the known template vocabulary. The rule requires elite and distinct alternative or consequence cues. It fits all 72 construction keys and 18 edited cue directions. It cannot distinguish elite control of people from elite control of systems in the citizens edit. [Outputs](results/ellipsis_cues.csv) include transcript fingerprints for verification. Only the constructed keys and intended edit directions are scored.

The [initial specification](ellipsis-plan.md) preceded the new run. [The exploratory check](boundaries-plan.md) followed inspection of the first model. No external registration is implied. [ellipsis.py](ellipsis.py) defines H, S, V, T, L and R in full. [boundaries.py](boundaries.py) gives all four relation questions. In the intervention on the ellipsis, A alone is authentic, B supplies [0,16), C [40,56), D both, E [0,78). F supplies [0,56), G leaves out [16,40), J adds [56,61) to D, M joins [0,16) and [65,78). The two sensitivity displays B2 and C2 force matching punctuation. All intervals refer to §174. A rewrite, two counterfactual edits and a blank are distinguished by the group and doc columns. Option 2 is unspecified and ? denotes an unresolved decision. The composed response is unresolved if either component is unresolved. Otherwise it takes L for an elite holder, and unspecified in every other case.

Two input batches contain 756 and 144 decisions per model respectively, or 2,700 decisions in three models including repeats. Six answer orders are mapped to semantic logits, never counted as independent observations. In the second batch the unedited newspaper spans, controlled cue variants and historical extracts are tagged separately. The A–E scores in Table 3 are from the first batch. Table 4 pairs A and E in the second batch. The secondary run changed one B answer. The total of 10,260 decisions verified by check.py includes the 7,560 choices in earlier studies. No inferential sampling claim follows.

## Optional re-extraction and scoring

In addition to the earlier local sources listed below, put two plain UTF-8 transcriptions in private/sources under names OpenLearn.txt and Post172.txt. The first is the unmodified initial long quotation in section 4 of session 8, from the sentence about increasing complexity through the clause about labor ending at the system, without attribution or outer quotation marks. Collapse whitespace, keep the typographic apostrophe and the ellipsis character, and use one final newline. The second contains newspaper paragraphs 172 to 177 including numeric paragraph labels and punctuation, separated by spaces. Paragraph 171 may precede them. The original run used the rendered newspaper with internal line breaks normalized as spaces. The six adjacent-token fingerprint sequences are verified before extraction. The historical texts and model weights are not distributed.

```bash
python revision/check.py --source --pdf
# For fresh inference on a separate copy with all local weights and sources
python revision/ellipsis.py --run
python revision/ellipsis_results.py
python revision/boundaries.py --run
python revision/boundaries_results.py
```

Use the local environment documented below. Do not overwrite a saved input manifest to force a match. If text has changed, record a new edition independently. To rebuild the author view, run `python revision/pack.py` with Markdown installed. Use `python revision/test_explorer.py` with Playwright and Chromium for a mobile and desktop smoke test.

## Author and reader roles

Make a private copy of author-check.csv to record the responsible author's source review. It maps each of the 38 sources to line numbers in paper.tex. The blank template is generated with author.py. No completed worksheet was used. Independent annotation is optional for this case study. The original scope-01 packet covers seven documents. F-01 covers 12 windows and F-02 covers 15. They are different protocols. None covers the new OpenLearn passage. The F-02 blank forms remain available for earlier material and should never be represented as completed validation.

## Earlier experiments

The notes below document the earlier batches. Table numbers in the older plans refer to their original drafts.

### Source switching in F.2

[Earlier figure](article/traces.png) aligns 15 local windows to paragraph 174. A 52-token run in the 2005 reconstruction and a 107-token run in [Moen](https://www.olemartinmoen.com/wp-content/uploads/unabomberpaperbioethics.pdf#page=3) have disjoint positions. The two glosses raise different questions about membership of the minority, one about command and one about possible exemption. That interpretation needs independent checking. Each 1995 position is counted once per window. The ten-document table in the earlier manuscript uses **whole web pages** for its three coverage columns. The new alignment uses **only the specified windows**. The two counts can differ.

- [additional_sources.csv](additional_sources.csv) specifies Moen's author PDF (journal issue 2019) and the reference transcription. The latter has the same 283 normalized adjacent-token fingerprints as the newspaper paragraph. No claim of direct textual descent follows. [locations.py](locations.py) finds all maximal contiguous runs of length at least three in both sequences. [Coordinates](results/locations.csv) use zero-based starts and a length. Counts use a union of reference positions at each threshold. The contiguous 21 positions [19,40) denote the modal qualification concerning ordinary control. The systems and welfare columns are intersections with diagnostic spans [41,56) and [254,273), without semantic classification. The latter can include short incidental matches.
- The [advance specification](switch-plan.md), [input hashes](switch.csv) and [constructed displays](constructed.csv) were committed locally before the new run. The historical contrasts were already partly known. Moen was identified while checking the literature. Neither the input pool nor the prior hypotheses constitute a prospective sample from all commentary. [Repeated questions](results/switch_repeat.csv) cover 16 of 32 joint questions with the long appendix per model. A prompt that appeared in two prior runs has two rows. No earlier answer differed across the 60 comparisons. The feature based on the single word private and the recoding checks are retrospective.
- The [new results](results/switch_summary.csv) contain overlapping groups. Filter on method mean, one model or pool, one group and one subset. Never sum all rows. The four history rows use group long and subsets text_Bringsjord, text_Messerly, text_Marti and text_Moen. The token counts 610 and 65 use the alignment tokenizer. The two sentences change both content and length. Neither shortening nor the known-boundary condition simulates a retriever.
- In [paired predictions](results/switch_pairs.csv), labels and predictions follow the two display positions. Code 0 means the person might retain control, 1 means they cannot and 2 means unspecified. The records use the term permission as shorthand for a modal possibility. A question mark marks a tie or missing supermajority. Both_exact counts pairs with two correct responses in the joint view. Selected_exact uses the same headings and only the requested words. Selected_only counts losses on adding the companion. Joint_only counts gains. Both_pass counts successful switches under both conditions. For different targets, same counts identical resolved responses, reversed counts swaps and yes_twice counts double affirmations. The equal stratum classifies correct pairs as exact first. See [individual predictions](results/switch_votes.csv) for all letter orders.
- With 72 constructed displays per wording, every ordered pair of codes occurs eight times per wording. For each model one frame includes all 36 ordered pairs of its six texts, including self-pairs. Analytical contrasts use both wordings, 144 constructed, 16 long and 16 short tests per model. Each switch test consists of two focus questions in each of two views. Three models give 528 tests and 2,112 aggregate choices. Each choice uses six option permutations. There were 2,544 distinct prompt strings per model in the new run. The 7,560 model choices across runs include repeats. No statistical test treats these as independent draws.
- [Lexical baseline](results/switch_lexical.csv) counts each display once, independently of question wording. [Alternative readings](results/switch_readings.csv) change or omit one source at a time. The appendix stays affirmative. A recoding can create same-answer pairs. A shared mistake across all the interpretations would evade this check.
- Run `python revision/switch.py --synthetic`, `python revision/locations.py`, `python revision/switch_results.py` and `python revision/alternatives.py` to reproduce the constructed inputs and summaries. The check with --source regenerates the coordinates and verifies the cached word counts, normalized fingerprints and input hashes. Use a fresh copy for regeneration. Do not replace any data manifest with a newly found edition.

The earlier five-model policy comparisons, actor deletion tests and constructed three-voice tasks remain in the package for scrutiny. Their political settings go beyond the historical question and are documented separately. None supplies independent judgments about reception.

## Different-author check in F.1

The ten-window and 2005 results are unchanged. The additional primary target is John Messerly. Stefan Marti is a boundary case. Danica Thiessen's qualification tests the reading of alternatives in prose only. See [the advance selection rule](transfer-plan.md), [the ordered selection record](transfer-selection.md) and [the extra source locations](external_sources.csv). The search and working readings were committed before inspecting the new models' choices. No external registration or independence of textual descent is implied.

Run `python revision/sensitivity.py` to regenerate the additional 84 aggregate choices, paired changes, strata and majority checks. The new CSV files are in results. In paired_summary.csv the condition minus masks the device qualification, sham masks 21 other tokens and intact presents the whole companion. The number label uses numbered extracts. The original target label check is included separately. A correct V answer in the summaries is unspecified. An affirmative answer is 0, a denial is 1. In paired_changes.csv, order 0 puts the target first. The primary score is based on mean logits. The majority check requires four of six individual orders to select one semantic answer. Ties and nonmajorities remain unresolved. The two adjacent passages are constructed displays. No evidence of direct citation by the later writer follows from joint presentation.

The appendix and commentary share a topic and the new tests deliberately concern omission. An always-unspecified strategy fails the reverse queries where the appendix is the focus. This exercise tests sensitivity to a change of companion, without claiming representative accuracy.

## Which contrasts were exploratory?

Read plan.md, challenge.md and followup.md in that order. These date the workflow, without an external preregistration. The additional 2005 text came from a documented search after fixing the original ten cases and before scoring its own passages. Its shared authorship with the encyclopedia limits its use for independent validation. The appendix versus body comparison and the critique versus note comparison followed reading that source. Prompt changes followed inspection of initial Qwen and Phi results. The two targeted masks were selected after the two-extract comparison. The same-length comparison masks differ in grammatical function and location. We did not sample all possible masks.

The initial 3,996 distinct controlled inputs include full, deleted and blank views, using all six orders. Adding the local view and other diagnostics gives 5,880 distinct prompts in the main run. Additional batches use 720, 576 and 288 prompts per model. Inputs overlap across batches. The reported 5,364 initial model-level aggregate choices include paired, repeated, blank, constructed and unscored diagnostic conditions. They are not 5,364 distinct texts. The F.1 follow-up uses 168 prompts per model for 84 additional model-level aggregate choices, for 5,448 altogether. Both the eight-token search and four-token chain thresholds were inspected on these materials. Witness selection and answer categories are purposive.

For the older transfer comparison, compare the paired extra runs with the single runs. Contrasts with different working codes have 48 outcomes per model. The text about masks refers to fresh numbered and named runs. One tie changes in a repeat of an intact prompt. The result on separate human powers uses only board-assembly pairs where issue and rule differ for a given voice. The earlier policy disagreement rates average fair binary ties. hard_discord counts only conflicts where no margin is tied. A disagreement fraction never measures audience attitudes.

## Optional re-extraction

Only if authorized local copies are available, put the ten saved HTML snapshots named by study/history/results/pages.csv in private/sources/ as ID.html, plus Bringsjord05.pdf, sep_2019_notes.html, JM.html, AutonomyReviews.pdf, PAN.html, Moen.pdf and UCD.pdf. See external_sources.csv and additional_sources.csv. The code verifies SHA-256 and does not fetch documents. The build used BeautifulSoup 4.15.0 with html.parser and PyMuPDF 2.2. Web content and tag indices can drift. Work with new snapshots in a separate copy. Verify that editorial content matches before comparing dates or text. Exact match coordinates for the original scan are cached in study/history/results/runs.csv. The input for that scan is described in study/history/align.py. The no-source check relies on cached coordinates, excerpt hashes and saved logits. It cannot independently attest to an inaccessible text.

```bash
python revision/check.py --source --pdf
```

The source check additionally verifies all rendered inputs from text and hashes, the 610-token match and note overlap. The entry's main paragraph window excludes its linked notes. Windows elsewhere in the article and the older actor spans use different boundaries. The normalized runs in transmission.csv are recorded as left-start.right-start.length, using matching blocks with autojunk disabled and a separate longest-run calculation. The maximal chain score in chains.csv may end in a different paragraph from end174. Retain both columns.

## Optional inference

The saved runs used a single L40 with BF16, Torch 2.8.0+cu128, Transformers 4.57.3, the native chat templates and no external service. Use the model identifiers and exact revisions in results/{qwen,phi,olmo}.json. CHECKPOINT_PARENT must contain models/qwen, models/phi and models/olmo with tokenizer, weights and a local hf_info.json giving id and sha. The loader is study/src/generative.py. Run in a separate copy as inference rewrites its score files. Compute the new summaries with evaluate.py.

```bash
export HF_HUB_OFFLINE=1
python revision/infer.py
python revision/extra.py --run
python revision/factor.py --run
python revision/cut.py --run
python revision/evaluate.py
python revision/external.py --run
python revision/sensitivity.py
python revision/switch.py --run
python revision/switch_results.py
```

One small change to infer.py during the original main batch added a prefix argument for the later output filenames. The original Qwen log lists the initial file digest, and subsequent logs list the revised digest. Main scoring logic is identical. The initial version is retained in the full Git history. Reruns can differ near a tie. All contextual deletions are constructed diagnostic variants. They should never be quoted as source passages.

## Independent reading protocol

Give only one blank file to each reader, Reader-A.html or Reader-B.html. The documents are the same in reverse order. The authors and outlets are visible at the links. The forms reveal no model outputs, preferred answers, or other reader's decisions. Reading is optional and unavailable windows may be skipped. Record source locations and concise paraphrases. Phase one is a free reading of voice, authority, affected party, modality and relation. Phase two locks that record and compares the reading with the source. Keep the two JSON exports private. Do not send the guide or results ahead of time. A researcher who has seen the analysis can conduct an author check but should not count as an independent reader.

```bash
python revision/compare.py A-final.private.json B-final.private.json
```

The comparator prints paired coverage and disagreements without exporting free text. Revisit each cited passage, report rival interpretations and record the impact of exclusions. F.2 has 15 windows from 14 works, adding Messerly, Marti and Moen. The locally saved identifier starts with F-02. The comparator also accepts a pair of earlier F-01 responses covering 12 windows, and rejects mixed versions. It recomputes long-appendix V matches separately for each reader and prints denominators by equal versus differing labels. Missing or indecisive V labels exclude the relevant pairs. The short companion was not independently marked. The two windows from one paper cannot be described as independent. Blank forms are artifacts for subsequent validation. The Playwright smoke tests create disposable test inputs only. pack.py uses Markdown and the supplied Korean font to rebuild the review and forms.
