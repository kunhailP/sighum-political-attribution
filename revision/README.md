# Who Is the Human in Human Control?

[Long paper](article/paper.pdf) · [One-page results](Overview.pdf) · [한국어 검토서](Review.html) · [Passage index](sources.csv) · [Working interpretations](readings.psv)

Research version F.2, 14 December 2026. The draft is AI-assisted. Interpretive decisions await author review. No independent reader labels, claims to priority over the chapter text of *Anti-Tech*, or inferences about acceptance are warranted. The analysis examines public writing about autonomy and political authority. It is critical of violence. Some linked materials discuss harm. No source text files, credentials or reader responses are included.

## The question

Which claims can be assigned to a critic's reconstruction of an argument when the critic appends a longer quotation? In a 2005 paper the qualification about ordinary people's equipment occurs in the appendix. In a coauthored encyclopedia article, the supervision condition is different while much of the earlier paper's objection recurs in a footnote. See the [AAAI paper](https://cdn.aaai.org/Symposia/Fall/2005/FS-05-06/FS05-06-004.pdf), [entry](https://plato.stanford.edu/archives/sum2019/entries/artificial-intelligence/#ref-44) and [note](https://plato.stanford.edu/archives/sum2019/entries/artificial-intelligence/notes.html#note-44).

Two critique notes prompted the reanalysis. Their original ZIP files were unavailable. The controlled examples and probes here are a new implementation. Earlier templates, archived coordinates and scores are included in the replication distribution. Earlier working papers are preserved separately in the full Git history.

## Verify

Use Python 3.10 or newer from the directory containing revision, study and scope. Only the standard library is required for the first command. Run in a writable copy. Verification recomputes derived summaries and checks them against the included outputs. The paper check adds PyMuPDF.

```bash
python revision/check.py
python revision/check.py --pdf
cd revision/article
tectonic paper.tex
```

The paper uses the ACL review style. The build has eight pages of body text including ethics, limitations and AI assistance, followed by two reference pages with 35 entries. The extra one-page overview is for the author. Regenerate it with `python revision/overview.py`. Figure 1 uses `python revision/figure.py`. Both use matplotlib.

| Evidence | Files | Unit |
|---|---|---|
| Historical comparison | sources.csv, readings.psv, results/transmission.csv, results/chains.csv | HTML p tags counted from zero and PDF pages counted from one |
| Ten primary windows | windows.csv and results/summary.csv, group reading | Four distinctions × two questions per window, with a separate blank test |
| Legacy six questions | group archive and group parallel | Actual words and constructed swaps are disjoint |
| Constructed reports | stimuli_blind.csv, group grid | 324 questions in four views |
| Additional source | extra.csv, results/transfer.csv and results/context.csv | Single and paired extracts, including both orders |
| Exploratory questions and masks | factors.csv, edits.csv, results/cross.csv and results/redactions.csv | Crossed changes and matched deletions |
| Original five-model comparisons | results/interfaces.csv, results/pairs.csv, results/authority.csv, results/authority_pairs.csv | Earlier margins rejoined using premise identity or shared voice |
| Each semantic choice | results/predictions.csv | Six permutations mapped to one decision, with votes in order |
| Model runs | results/*qwen*, *phi*, *olmo* | Raw semantic logits per order, prompt hashes, model revisions and hardware |

Zero-based token spans in code are half-open. Labels RHVW are documented in design.py, Table 1 and readings.psv. The reading ledger uses a vertical bar separator. A dot in the paper corresponds to option 2, unspecified, in the files. Option 0 marks the alternative, continued oversight, private permission, or freedom, respectively. Option 1 is the other substantive choice. A question mark indicates a tie. A dash is an intentionally unscored fragment. R links dependence to vulnerability, with no claim about the origin of elite power. The lexical cue check was written after reading the cases. Its one R error is Tinline. The H columns headed alt and link in cross.csv simply count options 0 and 1. Only R uses these as interpretations of alternatives and links.

## What F.2 adds

[Figure 1](article/traces.png) aligns 15 local windows to paragraph 174. A 52-token run in the 2005 reconstruction and a 107-token run in [Moen](https://www.olemartinmoen.com/wp-content/uploads/unabomberpaperbioethics.pdf#page=3) have disjoint positions. The two glosses raise different questions about membership of the minority, one about command and one about possible exemption. That interpretation needs independent checking. Each 1995 position is counted once per window. The ten-document table in the manuscript uses **whole web pages** for its three coverage columns. The new alignment uses **only the specified windows**. The two counts can differ.

- [additional_sources.csv](additional_sources.csv) specifies Moen's author PDF (journal issue 2019) and the reference transcription. The latter has the same 283 normalized adjacent-token fingerprints as the newspaper paragraph. No claim of direct textual descent follows. [locations.py](locations.py) finds all maximal contiguous runs of length at least three in both sequences. [Coordinates](results/locations.csv) use zero-based starts and a length. Counts use a union of reference positions at each threshold. The contiguous 21 positions [19,40) denote the modal qualification concerning ordinary control. The systems and welfare columns are intersections with diagnostic spans [41,56) and [254,273), without semantic classification. The latter can include short incidental matches.
- The [advance specification](switch-plan.md), [input hashes](switch.csv) and [constructed displays](constructed.csv) were committed locally before the new run. The historical contrasts were already partly known. Moen was identified while checking the literature. Neither the input pool nor the prior hypotheses constitute a prospective sample from all commentary. [Repeated questions](results/switch_repeat.csv) cover 16 of 32 joint questions with the long appendix per model. A prompt that appeared in two prior runs has two rows. No earlier answer differed across the 60 comparisons. The feature based on the single word private and the recoding checks are retrospective.
- The [new results](results/switch_summary.csv) contain overlapping groups. Filter on method mean, one model or pool, one group and one subset. Never sum all rows. The four history rows use group long and subsets text_Bringsjord, text_Messerly, text_Marti and text_Moen. The token counts 610 and 65 use the alignment tokenizer. The two sentences change both content and length. Neither shortening nor the known-boundary condition simulates a retriever.
- In [paired predictions](results/switch_pairs.csv), labels and predictions follow the two display positions. Code 0 means the person might retain control, 1 means they cannot and 2 means unspecified. The records use the term permission as shorthand for a modal possibility. A question mark marks a tie or missing supermajority. Both_exact counts pairs with two correct responses in the joint view. Selected_exact uses the same headings and only the requested words. Selected_only counts losses on adding the companion. Joint_only counts gains. Both_pass counts successful switches under both conditions. For different targets, same counts identical resolved responses, reversed counts swaps and yes_twice counts double affirmations. The equal stratum classifies correct pairs as exact first. See [individual predictions](results/switch_votes.csv) for all letter orders.
- With 72 constructed displays per wording, every ordered pair of codes occurs eight times per wording. For each model one frame includes all 36 ordered pairs of its six texts, including self-pairs. Analytical contrasts use both wordings, 144 constructed, 16 long and 16 short tests per model. Each switch test consists of two focus questions in each of two views. Three models give 528 tests and 2,112 aggregate choices. Each choice uses six option permutations. There were 2,544 distinct prompt strings per model in the new run. The 7,560 model choices across runs include repeats. No statistical test treats these as independent draws.
- [Lexical baseline](results/switch_lexical.csv) counts each display once, independently of question wording. [Alternative readings](results/switch_readings.csv) change or omit one source at a time. The appendix stays affirmative. A recoding can create same-answer pairs. A shared mistake across all the interpretations would evade this check.
- Run `python revision/switch.py --synthetic`, `python revision/locations.py`, `python revision/switch_results.py` and `python revision/alternatives.py` to reproduce the constructed inputs and summaries. The check with --source regenerates the coordinates and verifies the cached word counts, normalized fingerprints and input hashes. Use a fresh copy for regeneration. Do not replace any data manifest with a newly found edition.

The earlier five-model policy comparisons, actor deletion tests and constructed three-voice tasks remain in the package for scrutiny. Their political settings go beyond the historical question and are outside the F.2 manuscript. None supplies independent judgments about reception.

## Different-author check in F.1

The ten-window and 2005 results are unchanged. The additional primary target is John Messerly. Stefan Marti is a boundary case. Danica Thiessen's qualification tests the reading of alternatives in prose only. See [the advance selection rule](transfer-plan.md), [the ordered selection record](transfer-selection.md) and [the extra source locations](external_sources.csv). The search and working readings were committed before inspecting the new models' choices. No external registration or independence of textual descent is implied.

Run `python revision/sensitivity.py` to regenerate the additional 84 aggregate choices, paired changes, strata and majority checks. The new CSV files are in results. In paired_summary.csv the condition minus masks the device qualification, sham masks 21 other tokens and intact presents the whole companion. The number label uses numbered extracts. The original target label check is included separately. A correct V answer in the summaries is unspecified. An affirmative answer is 0, a denial is 1. In paired_changes.csv, order 0 puts the target first. The primary score is based on mean logits. The majority check requires four of six individual orders to select one semantic answer. Ties and nonmajorities remain unresolved. The two adjacent passages are constructed displays. No evidence of direct citation by the later writer follows from joint presentation.

The appendix and commentary share a topic and the new tests deliberately concern omission. An always-unspecified strategy fails the reverse queries where the appendix is the focus. This exercise tests sensitivity to a change of companion, without claiming representative accuracy.

## Which contrasts were exploratory?

Read plan.md, challenge.md and followup.md in that order. These date the workflow, without an external preregistration. The additional 2005 text came from a documented search after fixing the original ten cases and before scoring its own passages. Its shared authorship with the encyclopedia limits its use for independent validation. The appendix versus body comparison and the critique versus note comparison followed reading that source. Prompt changes followed inspection of initial Qwen and Phi results. The two targeted masks were selected after the two-extract comparison. The same-length comparison masks differ in grammatical function and location. We did not sample all possible masks.

The initial 3,996 distinct controlled inputs include full, deleted and blank views, using all six orders. Adding the local view and other diagnostics gives 5,880 distinct prompts in the main run. Additional batches use 720, 576 and 288 prompts per model. Inputs overlap across batches. The reported 5,364 initial model-level aggregate choices include paired, repeated, blank, constructed and unscored diagnostic conditions. They are not 5,364 distinct texts. The F.1 follow-up uses 168 prompts per model for 84 additional model-level aggregate choices, for 5,448 altogether. Both the eight-token search and four-token chain thresholds were inspected on these materials. Witness selection and answer categories are purposive.

For Table 3 compare the paired extra runs with the single runs. Contrasts with different working codes have 48 outcomes per model. The text about masks refers to fresh numbered and named runs. One tie changes in a repeat of an intact prompt. The result on separate human powers uses only board-assembly pairs where issue and rule differ for a given voice. The earlier policy disagreement rates average fair binary ties. hard_discord counts only conflicts where no margin is tied. A disagreement fraction never measures audience attitudes.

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

## Author verification

Make a private copy of [author-check.csv](author-check.csv) before working. The first 15 rows cross five questions with chapters 6 to 8 of *Anti-Tech*. The remaining 35 connect cited works to the line numbers in paper.tex. These are open questions. All statuses start unreviewed. Record the edition, page, alternative interpretation and proposed change without distributing any source text. A blank version can be generated from the source with `python revision/author.py`. The worksheet, annotated readings and overview reveal hypotheses, so keep them away from independent readers until both records have been collected.

## Independent reading protocol

Give only one blank file to each reader, Reader-A.html or Reader-B.html. The documents are the same in reverse order. The authors and outlets are visible at the links. The forms reveal no model outputs, preferred answers, or other reader's decisions. Reading is optional and unavailable windows may be skipped. Record source locations and concise paraphrases. Phase one is a free reading of voice, authority, affected party, modality and relation. Phase two locks that record and compares the reading with the source. Keep the two JSON exports private. Do not send the guide or results ahead of time. A researcher who has seen the analysis can conduct an author check but should not count as an independent reader.

```bash
python revision/compare.py A-final.private.json B-final.private.json
```

The comparator prints paired coverage and disagreements without exporting free text. Revisit each cited passage, report rival interpretations and record the impact of exclusions. F.2 has 15 windows from 14 works, adding Messerly, Marti and Moen. The locally saved identifier starts with F-02. The comparator also accepts a pair of earlier F-01 responses covering 12 windows, and rejects mixed versions. It recomputes long-appendix V matches separately for each reader and prints denominators by equal versus differing labels. Missing or indecisive V labels exclude the relevant pairs. The short companion was not independently marked. The two windows from one paper cannot be described as independent. Blank forms are artifacts for subsequent validation. The Playwright smoke tests create disposable test inputs only. pack.py uses Markdown and the supplied Korean font to rebuild the review and forms.
