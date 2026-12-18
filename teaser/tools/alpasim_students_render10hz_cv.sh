#!/usr/bin/env bash
# Run alpasim_students_render10hz_cv.py with the garage's Alpasim python (runtime, controller, renderer stubs), as
# distill/rerender.sh does. No model calls; one NuRec renderer container on --gpu.
set -euo pipefail
REPO=/mnt/efs/users/rod/repos/AgenticDriver-teacher
GARAGE=$(readlink -f "$REPO/third_party/py123d_garage")
A="$(readlink -f "$GARAGE/lib/alpasim/alpasim/src")"
GARAGE_PYTHON=$GARAGE/lib/alpasim/alpasim/.venv/bin/python
export PYTHONPATH="$(readlink -f "$GARAGE/src"):$A/controller:$A/plugins${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1
umask 002
cd /mnt/efs/users/rod/cvpr_supp_demos/scripts
exec "$GARAGE_PYTHON" -W ignore alpasim_students_render10hz_cv.py "$@"
