# F.11 복구 안내

[원고 PDF](../f11/paper.pdf)와 [그림 세 장 및 LaTeX 원본](../f11/)은 이 저장소에서 바로 열 수 있습니다. 아래 명령은 새 컴퓨터에서 F.11을 고정해 받습니다. Git과 Python 3.10 이상이면 저장된 점수로 표와 핵심 결과를 다시 계산할 수 있습니다.

```sh
git clone --branch f11 --single-branch https://github.com/kunhailP/sighum-political-attribution.git ellipsis-f11
cd ellipsis-f11
python3 scripts/verify_f11.py
```

마지막에 `F.11 checks passed.`가 표시되는지 확인합니다. 두 체크섬 목록과 원점수 42,912행을 읽어 7,152개 판정을 검산합니다. GPU, 모델 가중치, API 키는 이 단계에서 쓰지 않습니다.

## 검토할 파일

| 목적 | 위치 |
| --- | --- |
| 원고와 참고문헌 | [paper.tex](../f11/paper.tex) · [references.bib](../f11/references.bib) |
| 원점수와 실행 환경 | [revision/results](../revision/results/) |
| 9개 지문의 문구별 판정 | [F10-wording.csv](../F10-wording.csv) |
| 보기 순서와 채점 방식 | [F11-order.csv](../F11-order.csv) |
| 지문 고정과 질문 고정 비교 | [F11-pairs.csv](../F11-pairs.csv) |
| 원문 위치, 발췌 구간과 해시 | [출처 목록](../sources-F6.csv) · [선정 기록](../revision/screen/) |
| 재현 절차 | [F.11 분석](../F11-REPRODUCTION.md) · [원문과 모델 재실행](../F6-REPRODUCTION.md) |

## PDF 검증과 재조판

PDF 검사에는 PyMuPDF가 추가로 필요합니다. 아래 예시는 Linux와 macOS의 가상 환경에서 실행합니다.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install PyMuPDF
.venv/bin/python scripts/verify_f11.py --pdf
```

Tectonic을 설치한 환경에서는 `f11` 폴더의 복사본에서 `tectonic paper.tex`로 조판합니다. 원본의 체크섬을 보존하기 위해 별도 폴더를 사용합니다. 기존 그림 PDF를 그대로 쓸 수 있습니다. 그림 자체를 다시 만들 때는 작업용 저장소 사본의 루트에서 `.venv/bin/python f11/figures.py`를 실행합니다.

## 원문 재검증과 추론

저자 검토표, 전체 원문 사본, 판독자 응답과 모델 가중치는 공개 배포 대상에서 제외했습니다. 원문 재검증이 필요하면 별도로 보관한 자료에서 `private/sources/`를 이 저장소 루트에 복원합니다. 원문이 없는 환경에서도 위 공개 점수 검산은 가능합니다.

```sh
.venv/bin/python -m pip install beautifulsoup4
.venv/bin/python scripts/verify_f11.py --source --pdf
```

새 GPU 추론에는 [기존 실행 절차](../F6-REPRODUCTION.md)와 각 체크포인트의 고정 리비전이 필요합니다. 기존 점수는 보존하고 새 추론은 작업용 복사본에서 진행합니다. 사용한 모델 버전은 [Qwen](../revision/results/frames_qwen.json), [Phi](../revision/results/frames_phi.json), [OLMo](../revision/results/frames_olmo.json) 실행 기록에 있습니다.

## 버전 구분

F.11 원고를 반영한 커밋은 `70122d7`입니다. `f11` 태그는 복구 문서와 점검 도구까지 포함한 스냅샷입니다. `paper/`, `f5/`, `f6/`는 이전 설계와 원고입니다. 버전이 다른 문서의 표와 판독 상태를 합산하지 않습니다. 이 저장소에는 저자 정보가 나타날 수 있으므로 익명 심사에는 원고 PDF만 별도로 사용합니다.
