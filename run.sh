#!/usr/bin/env bash
set -e
export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
python -m unittest discover -s tests -v
