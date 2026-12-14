set -eu
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=2
python src/analysis.py
python src/ablate.py
python src/measurement.py
python src/report.py

python src/diagnostics.py
python src/sequence.py
