#!/usr/bin/env bash
cd /home/user/final-fix; . /home/user/venv-final/bin/activate; export GIT_CONFIG_COUNT=0
P=/home/user/proof-fix; : > $P/summary.txt
run() { name=$1; shift; "$@" > $P/$name.log 2>&1; echo "$name exit=$?" >> $P/summary.txt; }
echo "head $(git rev-parse HEAD)" >> $P/summary.txt
run dev-check        python3 scripts/astrid_dev.py check
run dev-check-base   python3 scripts/astrid_dev.py check --base origin/main --body-file /home/user/proof/pr-body.md
run skills-build     python3 scripts/astrid_dev.py skills build
run skills-check     python3 scripts/astrid_dev.py skills check
run otto-list        otto list
run otto-check       otto check
run otto-pipelines   otto pipeline list
run unit-suite       python3 -m unittest discover -s scripts -p "test_*.py"
echo DONE >> $P/summary.txt
