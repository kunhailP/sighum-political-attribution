# Who Is the Human in Human Control?

[Long paper](article/paper.pdf) · [One-page results](Overview.pdf) · [한국어 검토서](Review.html) · [Passage index](sources.csv) · [Working interpretations](readings.psv)

Research version F.1, 14 December 2026. The draft is AI-assisted. Interpretive decisions await author review. No independent reader labels, claims to priority over the chapter text of *Anti-Tech*, or inferences about acceptance are warranted. The analysis examines public writing about autonomy and political authority. It is critical of violence. Some linked materials discuss harm. No source text files, credentials or reader responses are included.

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

The paper uses the ACL review style. The build has eight pages of body text including ethics, limitations and AI assistance, followed by two reference pages with 30 entries. The extra one-page overview is for the author. Regenerate it with `python revision/overview.py`. Figure 1 uses `python revision/figure.py`. Both use matplotlib.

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

## Different-author check in F.1

The ten-window and 2005 results are unchanged. The additional primary target is John Messerly. Stefan Marti is a boundary case. Danica Thiessen's qualification tests the reading of alternatives in prose only. See [the advance selection rule](transfer-plan.md), [the ordered selection record](transfer-selection.md) and [the extra source locations](external_sources.csv). The search and working readings were committed before inspecting the new models' choices. No external registration or independence of textual descent is implied.

Run `python revision/sensitivity.py` to regenerate the additional 84 aggregate choices, paired changes, strata and majority checks. The new CSV files are in results. In paired_summary.csv the condition minus masks the device qualification, sham masks 21 other tokens and intact presents the whole companion. The number label uses numbered extracts. The original target label check is included separately. A correct V answer in the summaries is unspecified. A permission answer is 0, a denial is 1. In paired_changes.csv, order 0 puts the target first. The primary score is based on mean logits. The majority check requires four of six individual orders to select one semantic answer. Ties and nonmajorities remain unresolved. The two adjacent passages are constructed displays. No evidence of direct citation by the later writer follows from joint presentation.

The appendix and commentary share a topic and the new tests deliberately concern omission. An always-unspecified strategy fails the reverse queries where the appendix is the focus. This exercise tests sensitivity to a change of companion, without claiming representative accuracy.

## Which contrasts were exploratory?

Read plan.md, challenge.md and followup.md in that order. These date the workflow, without an external preregistration. The additional 2005 text came from a documented search after fixing the original ten cases and before scoring its own passages. Its shared authorship with the encyclopedia limits its use for independent validation. The appendix versus body comparison and the critique versus note comparison followed reading that source. Prompt changes followed inspection of initial Qwen and Phi results. The two targeted masks were selected after the two-extract comparison. The same-length comparison masks differ in grammatical function and location. We did not sample all possible masks.

The initial 3,996 distinct controlled inputs include full, deleted and blank views, using all six orders. Adding the local view and other diagnostics gives 5,880 distinct prompts in the main run. Additional batches use 720, 576 and 288 prompts per model. Inputs overlap across batches. The reported 5,364 initial model-level aggregate choices include paired, repeated, blank, constructed and unscored diagnostic conditions. They are not 5,364 distinct texts. The F.1 follow-up uses 168 prompts per model for 84 additional model-level aggregate choices, for 5,448 altogether. Both the eight-token search and four-token chain thresholds were inspected on these materials. Witness selection and answer categories are purposive.

For Table 3 compare the paired extra runs with the single runs. Contrasts with different working codes have 48 outcomes per model. The text about masks refers to fresh numbered and named runs. One tie changes in a repeat of an intact prompt. The result on separate human powers uses only board-assembly pairs where issue and rule differ for a given voice. The earlier policy disagreement rates average fair binary ties. hard_discord counts only conflicts where no margin is tied. A disagreement fraction never measures audience attitudes.

## Optional re-extraction

Only if authorized local copies are available, put the ten saved HTML snapshots named by study/history/results/pages.csv in private/sources/ as ID.html, plus Bringsjord05.pdf, sep_2019_notes.html, JM.html, AutonomyReviews.pdf and PAN.html. See external_sources.csv for the last three. The code verifies SHA-256 and does not fetch documents. The build used BeautifulSoup 4.15.0 with html.parser and PyMuPDF 2.2. Web content and tag indices can drift. Work with new snapshots in a separate copy. Verify that editorial content matches before comparing dates or text. Exact match coordinates for the original scan are cached in study/history/results/runs.csv. The input for that scan is described in study/history/align.py. The no-source check relies on cached coordinates, excerpt hashes and saved logits. It cannot independently attest to an inaccessible text.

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
```

One small change to infer.py during the original main batch added a prefix argument for the later output filenames. The original Qwen log lists the initial file digest, and subsequent logs list the revised digest. Main scoring logic is identical. The initial version is retained in the full Git history. Reruns can differ near a tie. All contextual deletions are constructed diagnostic variants. They should never be quoted as source passages.

## Independent reading protocol

Give only one blank file to each reader, Reader-A.html or Reader-B.html. The documents are the same in reverse order. The authors and outlets are visible at the links. The forms reveal no model outputs, preferred answers, or other reader's decisions. Reading is optional and unavailable windows may be skipped. Record source locations and concise paraphrases. Phase one is a free reading of voice, authority, affected party, modality and relation. Phase two locks that record and compares the reading with the source. Keep the two JSON exports private. Do not send the guide or results ahead of time. A researcher who has seen the analysis can conduct an author check but should not count as an independent reader.

```bash
python revision/compare.py A-final.private.json B-final.private.json
```

The comparator prints paired coverage and disagreements without exporting free text. Revisit each cited passage, report rival interpretations and record the impact of exclusions. The 12 original windows come from 11 works. The F.1 transfer texts are separate from these unchanged forms. The two windows from one paper cannot be described as independent. Blank forms are artifacts for subsequent validation. The Playwright smoke tests create disposable test inputs only. pack.py uses Markdown and the supplied Korean font to rebuild the review and forms.
