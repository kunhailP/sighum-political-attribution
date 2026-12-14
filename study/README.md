# Speaker attribution experiments

The first set of experiments in [Who Decides What?](../paper/paper.pdf) compares two speakers making claims about the same decision. Run the commands below from this directory. Use the [repository guide](../docs/Reproduction.md) for the second experiment and the complete manuscript.

## Offline verification

Use a fresh extraction with Python 3.12.3. The first two commands need only standard tools. The checksum file covers the released files prior to rebuilding.

    sha256sum --check --quiet CHECKSUMS.sha256
    python verify.py

To regenerate tables and the figure from the saved numerical margins without an inference server or GPU, run in a virtual environment.

    python -m pip install -r requirements-analysis.txt
    bash compute.sh
    python verify.py
    (cd history && python align.py && python probes.py)

History replays coverage and hyperlink calculations using coordinates. It does not establish the attribution or legal availability of the primary texts. Table 1 is typeset from the five rows checked in verify.py. For refitting the optional sparse controls, run python src/ablate.py --train before compute.sh. The provided cv_scores.csv suffices otherwise.

## Reading results

- results/overview.csv summarizes the primary 2,304 passages per model. For a single query, exact ties receive 0.5. Paired prevalence integrates two independent fair tie breaks. Column correct_pair in overview uses that convention. The separate results/summary.csv column both for kind ALL and the full column of paper/t_order.tex are strict. An exact tie fails a strict pair. No option-order passes are counted as independent texts.
- results/all_interfaces.csv reports the full 5 × 3 × 2 comparison. Each form condition has 576 passages from the same 3 domains, with 288 discordant. The estimand q is predicted positive prevalence, f is false disagreement and s is sensitivity. Accuracy is balanced because the two classes have equal size. Paired orientation is correct on both answers conditional on true difference. Direct questions never reveal orientation.
- Matched forms reuse a subset of the primary grid. Mixed pairs use reviewer template index XOR 4. Swapped pairs use XOR 5. Each pairing is a bijection. Conditions also differ in vocabulary and constructions, so no effect of word order alone is identified. See results/shortcuts.csv. Matched, mixed and swapped data are repeated observations of the design. The intermediate file interfaces.csv contains only the first two conditions. For all results use all_interfaces.csv.
- results/documentary.csv and windows_manifest.csv concern three selected windows with local evidence. M denotes a machine answer, E an elite answer. ME is our proposed ordered reading, not an annotation consensus. Two passages quote common material. These six questions concern two activities in a document. They are not source versus commentator disagreement judgments.
- The two source anchors come from 1995 paragraphs 173 and 174 via Phillipson. Historical clauses with constructed glosses are distinct from the three actual page windows. Earlier stimuli included errors in number agreement. We corrected all affected bridge, stress and role-cue conditions and reran them for every model. The paired counts before and after correction are in results/grammar.csv. This release includes the revised item scores.
- results/balance.csv and bounded.csv detail the crossing point and bounded inversion check. results/model_runs.csv, additional_runs.csv and opposite_runs.csv contain exact revisions. Raw CSV names start with control, news, alias, bridge, tags, stress, mixed, direct, swapped, compare, or windows. The suffix is the model key. The alternate-prompt runs add _alt. Positive full margins favor option zero. For direct and compare the isolate field simply repeats the premise and must never be treated as a second test.
- There are 68,694 question-by-model rows in the revised analysis, including repeated and diagnostic conditions. This is not an effective sample size. The code checks row identities, margins, pairings, selected aggregate results and consistency of table inclusion.
- There was no public preregistration. The final opposite-position challenge followed inspection of the first results. The updated scripts are provided. No API credentials are used.

## Optional fresh inference

The numerical replay above works without any third-party texts. To rerun all inference use an independent copy, compatible CUDA PyTorch 2.8.0 (original build +cu128), and a GPU with sufficient memory. The run used an NVIDIA L40. The repository omits model weights, article text, audio, archived pages and news recombinations. Only use sources you may access under applicable terms. Name replacement affects solely marked speakers in the news comparison. The checkpoint loader requests pinned revisions and checks file hashes. Near-ties can change with precision, device and batching.

    set -eu
    mkdir -p models
    python -m pip install -r requirements-inference.txt
    python src/models.py deberta roberta qwen
    python src/extras.py
    curl -fL https://raw.githubusercontent.com/THUNLP-MT/DirectQuote/main/data/truecased.txt -o data/truecased.txt
    python src/data.py
    python src/secondary.py "$PHILLIPSON"
    python src/stress.py "$PHILLIPSON"
    python src/tags.py
    python src/contrast.py
    python src/order_control.py
    python src/windows.py "$JOY" "$HEWITT" "$PHILLIPSON"
    unset ALT_PROMPT
    for m in roberta deberta qwen; do python src/infer.py "$m" control news; done
    for m in phi olmo; do python src/generative.py "$m" control news; done
    for m in roberta deberta phi qwen olmo; do python src/generative.py "$m" alias; done
    python src/additional.py roberta deberta qwen phi olmo
    python src/extraprobe.py
    python src/readingtest.py
    bash compute.sh
    python verify.py

Set JOY, HEWITT and PHILLIPSON to permitted snapshots in history/results/pages.csv for Joy, hewitt_2026 and film_2026. Changed pages may no longer match. Do not silently relax the expected window hashes. For a synthetic-only rerun use the included control, mixed, direct, swapped, compare files and invoke python src/generative.py MODEL mixed direct swapped compare for each model key.

Source verification is documented in [the bibliography audit](../review/Sources.csv). Items were checked for bibliographic identity. Expert review of historical readings, source attribution and relevant scholarly priority is still pending. Reviewers must not receive the analysis or internal rehearsal materials when a blind reading is sought.
