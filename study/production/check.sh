#!/bin/zsh
# Run from the project root. Only local, recorded responses are used.
set -eu -o pipefail
export PYTHONPATH=code
function run_course_python() { uv run --offline --with-requirements requirements.txt python -B "$@"; }
if [[ "${1:-}" != "--snapshot" ]]; then
    run_course_python code/test_final.py -q
    run_course_python -m study.test_protocol -q
    run_course_python -m paired.test_paired -q
    run_course_python review/terra/check.py
    run_course_python study/production/replay_frozen.py
    exit 0
fi
shasum -a 256 -c final/protocol.sha256 | tail -2
run_course_python code/audit_final.py | cmp - final/audit.json
run_course_python -m study.preflight | cmp - study/records/splits.json
run_course_python -m study.coverage | cmp - study/records/v2.json
run_course_python -m study.coverage --lead | cmp - study/records/v2.1.json
run_course_python -m study.routing_eval | cmp - study/records/v3.1.json
run_course_python -m study.checks | cmp - study/records/v4.json
run_course_python -m study.transfer | cmp - study/records/v8.json
run_course_python -m study.baseline_review | cmp - study/records/v10.json
run_course_python -m study.test_recovery -q
run_course_python -m study.test_comparison -q
run_course_python -m study.test_diagnostics -q
run_course_python -m study.test_reconcile -q
run_course_python -m study.ceiling | cmp - study/records/v12.json
run_course_python -m study.overlap | cmp - study/records/v13.json
run_course_python -m study.reconcile study/review/A1125525.csv | cmp - study/records/v14.json

echo ALL_REPLAYED
run_course_python study/production/selection.py | cmp - study/records/v15.json
run_course_python study/production/signal.py study/runs/dev-* | cmp - study/records/v15-signal.json
run_course_python -m study.compare study/runs/dev-* study/runs/fixed-* | cmp - study/records/v16.json
run_course_python study/production/cues.py | cmp - study/records/v16-cues.json
run_course_python study/production/results.py | cmp - study/records/results.json
run_course_python study/production/results.py --paired | cmp - study/records/paired.json
run_course_python study/production/signal.py study/runs/dev-* study/runs/ablation-* study/runs/independent-* study/runs/official | cmp - study/records/signal.json
run_course_python -m study.reconcile study/runs/official/review.csv --run study/runs/official | cmp - study/records/official-review.json
run_course_python study/production/diagnostics.py | cmp - study/records/v21.json
run_course_python study/production/replay_demo.py
run_course_python release-review/live-gpt/replay.py
run_course_python -m paired.analysis | cmp - study/paired/summary.json
run_course_python -m paired.review | cmp - study/paired/diagnostics.json
run_course_python -m paired.review --csv | cmp - study/paired/A1125525.csv
run_course_python -m retrieval_trial.test_trial -q
run_course_python -m retrieval_trial.screen | cmp - study/retrieval_trial/dev.json
run_course_python -m retrieval_trial.screen --independent | cmp - study/retrieval_trial/independent.json
run_course_python -m retrieval_trial.checks | cmp - study/retrieval_trial/anchors.json
run_course_python -m retrieval_trial.results --coverage | cmp - study/retrieval_trial/coverage.json
run_course_python -m retrieval_trial.matrix | cmp - study/retrieval_trial/A1125525.csv
run_course_python -m retrieval_trial.test_results -q
run_course_python -m retrieval_trial.results | cmp - study/retrieval_trial/summary.json
run_course_python -m retrieval_trial.results --csv | cmp - study/retrieval_trial/review/A1125525.csv
if [[ "${1:-}" != "--snapshot" ]]; then
    run_course_python code/test_final.py -q
    run_course_python -m study.test_protocol -q
    run_course_python -m paired.test_paired -q
    run_course_python review/terra/check.py
    run_course_python study/production/replay_frozen.py
    exit 0
fi
shasum -a 256 -c study/fresh/questions.sha256
run_course_python -m retrieval_trial.test_fresh -q
run_course_python -m retrieval_trial.fresh_inputs | cmp - study/fresh/A1125525.csv
run_course_python -m retrieval_trial.fresh_diagnostics | cmp - study/fresh/diagnostics.json
echo GPT_AUDITED
if [[ "${1:-}" != "--snapshot" ]]; then
    run_course_python code/test_final.py -q
    run_course_python -m study.test_protocol -q
    run_course_python -m paired.test_paired -q
    run_course_python review/terra/check.py
    run_course_python study/production/replay_frozen.py
    exit 0
fi
shasum -a 256 -c study/memory_v3/questions.sha256
run_course_python -m memory_v3.test_v3 -q
run_course_python -m memory_v3.archive | cmp - study/memory_v3/archive.json
run_course_python -m memory_v3.retrospective | cmp - study/memory_v3/retrospective.json
run_course_python -m memory_v3.retrospective --csv | cmp - study/memory_v3/A1125525.csv
run_course_python -m memory_v3.extractive --legacy | cmp - study/memory_v3/extractive_initial.json
run_course_python -m memory_v3.extractive | cmp - study/memory_v3/extractive.json
run_course_python -m memory_v3.score | cmp - study/memory_v3/summary.json
run_course_python -m memory_v3.score --sheet | cmp - study/memory_v3/review/A1125525.csv
run_course_python -m memory_v3.paired_review | cmp - study/memory_v3/pairs.json
run_course_python -m memory_v3.paired_review --csv | cmp - study/memory_v3/pairs.csv
echo MEMORY_V3_PAIRED_AUDITED
run_course_python -m memory_v3.test_hard -q
run_course_python -m memory_v3.hard_review --coverage | cmp - study/memory_hard/coverage.csv
run_course_python -m memory_v3.hard_review --novelty | cmp - study/memory_hard/novelty.json
run_course_python -m memory_v3.hard --sheet | cmp - study/memory_hard/review/A1125525.csv
run_course_python -m memory_v3.hard --score | cmp - study/memory_hard/summary.json
run_course_python -m memory_v3.hard_review --csv | cmp - study/memory_hard/pairs.csv
run_course_python -m memory_v3.hard_review | cmp - study/memory_hard/pairs.json
run_course_python -m memory_v3.citation_placement --csv | cmp - study/memory_hard/placement.csv
echo MEMORY_HARD_AUDITED
run_course_python -m memory_v3.test_cost -q
run_course_python -m memory_v3.cost_trial --sheet | cmp - study/memory_cost/review/A1125525.csv
run_course_python -m memory_v3.cost_review | cmp - study/memory_cost/summary.json
run_course_python -m memory_v3.cost_review --csv | cmp - study/memory_cost/pairs.csv
echo MEMORY_COST_AUDITED
run_course_python -m memory_v4.test_v4 -q
run_course_python -m memory_v4.trial
run_course_python -m memory_v4.report
run_course_python -m memory_v4.audit --check
run_course_python study/production/curve_diagnostics.py
echo MEMORY_V4_CURVE_AUDITED
run_course_python -m memory_v5.test_v5 -q
run_course_python -m memory_v5.trial
run_course_python -m memory_v5.report
run_course_python -m memory_v5.audit --check
run_course_python study/production/v5_evidence.py
echo MEMORY_V5_CURVE_AUDITED
run_course_python -m memory_v6.test_v6 -q
run_course_python -m memory_v6.trial
run_course_python -m memory_v6.report
run_course_python -m memory_v6.audit --check
run_course_python study/production/v6_citations.py | cmp - study/memory_v6/sensitivity.csv
echo MEMORY_V6_CURVE_AUDITED
