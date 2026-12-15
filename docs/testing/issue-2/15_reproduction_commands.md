# US-01 reproduction • Python 3.12

Start in the target root. Use a fresh disposable environment. The macOS run used Python 3.12, coverage 7.18.0, Pynguin 0.48.0 and Z3 5.5.0.0. Linux execution is NOT RUN. Review the dependency pins for the lab interpreter.

```sh
python3.12 -m venv .venv-story
. .venv-story/bin/activate
python -m pip install -r scripts/story-requirements.txt
python scripts/run_story_tests.py --story 2
python scripts/run_story_tests.py --story 2 --group blackbox
python scripts/run_story_tests.py --story 2 --group whitebox
python scripts/run_story_tests.py --story 2 --group research
for t in equivalence_partitioning boundary_value category_partition random_testing condition_testing loop_testing statement_testing branch_testing mutation_testing symbolic_execution concolic_testing
do
  python scripts/run_story_tests.py --story 2 --technique "$t"
done
python scripts/run_story_tests.py --all
```

Each timestamped directory under .story-results/issue-2 contains the selected evidence. Inspect terminal.txt, coverage.json, functions.json, html/index.html, cases.json and traces.json. Branch mode collects both statements and arcs. The all option also runs both pytest roots separately and returns a failure status on regression errors. No generated Python is executed by the manual runner.

## Lab 8

```sh
cd docs/testing/issue-2
/usr/local/tslgenerator/bin/TSLgenerator-linux registration.txt -o registration.tsl
/usr/local/tslgenerator/bin/TSLgenerator-linux channels.txt -o channels.tsl
cd ../../..
python scripts/run_story_tests.py --story 2 --technique category_partition
```

On macOS the source build used alexorso/tslgenerator revision 1c05905, make in MacOSX, and the resulting tsl executable with the same arguments.

## Labs 9 and 10

Run Pynguin only in a disposable environment without secrets. Inspect each generated file before replay. The scripts isolate input files and runtime data but are not an OS sandbox. Retain the printed output path. The generator uses separate NONE and MUTATION_ANALYSIS runs for BRANCH and LINE, seed 0, RANDOM, five seconds, 30 test executions a 12-mutant cap and --post-process False. Wall time, worker scheduling and dependencies can affect generation.

```sh
PYNGUIN_DANGER_AWARE=1 pynguin --version
PYNGUIN_DANGER_AWARE=1 pynguin --help
python scripts/generate_story_tests.py services.asset_service models.asset_request terminal.asset_manager
run=$(ls -dt .story-results/issue-2/generation-* | head -1)
find "$run" -name 'test_*.py' -print
# After reviewing the generated files
python scripts/replay_generated.py "$run"/*/*/*/generated/test_*.py
python scripts/check_registration_mutants.py
```

The replay script writes cases.xml and a separate diagnostic.xml using --runxfail. The second replay diagnoses exceptions without affecting the original verdicts. It records independent coverage.py line and branch counts in each metric directory. The manual mutant script uses temporary copies and reports failures by test method. The runner invokes that script for mutation_testing.

## Terminal smoke check

```sh
export ITAM_DATA_DIR="$(mktemp -d)"
python -m database.seed
python cli.py
python -m pytest -q tests/cli tests/test_registration_api.py
```

Use a temporary demo account, register an asset, exit and check the saved inventory in ITAM_DATA_DIR. Do not run seed against a live data directory.

## Baseline and saved evidence

Run `python scripts/compare_registration_baseline.py` from a clone containing commit 19902de. It exports an archive without changing branches and compares both pytest roots, followed by a separate asset-only diagnostic for each revision. The command returns a nonzero code when any suite fails. No missing service functions are patched into production.

Local output directories under .story-results/issue-2 are 20261215-124156-294886 (manual suites and union.json), baseline-20261215-124242-539494 (regression logs) and generation-20261215-124109-024226 (final Pynguin runs). Use the per-technique traces.json files for concrete inputs and observed paths. See 05 for the timeout investigation. With the same seed, generation can still vary by interpreter, scheduling and tool version.
