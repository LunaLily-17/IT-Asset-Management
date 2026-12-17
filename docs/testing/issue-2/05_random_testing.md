# US-01 • Lab 9 • Pynguin investigation

Pynguin 0.48.0 used RANDOM, seed 0, PYTHONHASHSEED 0, five seconds, 30 test executions and a maximum of 12 checked mutants. Local results are under .story-results/issue-2/generation-20261215-124109-024226. Each run used disposable copies of Python files and isolated data. Modes NONE and MUTATION_ANALYSIS ran independently with BRANCH and LINE objectives. Each percentage in the Pynguin column measures that objective. The final two coverage counts are independent coverage.py replays of the full named module. 0/0 means no measurable branch arcs.

|Mode|Module|Metric|Pynguin|Passed|Xfailed|Failed|Lines|Branches|Reported survivors|
|---|---|---|---|---|---|---|---|---|---|
|MUTATION_ANALYSIS|models.asset_request|BRANCH|36.0%|0|30|0|80/89|0/6|0|
|MUTATION_ANALYSIS|models.asset_request|LINE|88.2%|0|30|0|80/89|0/6|0|
|MUTATION_ANALYSIS|services.asset_service|BRANCH|17.3%|23|7|0|68/188|14/80|11|
|MUTATION_ANALYSIS|services.asset_service|LINE|31.6%|23|7|0|68/188|14/80|11|
|MUTATION_ANALYSIS|terminal.asset_manager|BRANCH|42.9%|0|30|0|12/26|0/0|12|
|MUTATION_ANALYSIS|terminal.asset_manager|LINE|35.1%|0|30|0|12/26|0/0|12|
|NONE|models.asset_request|BRANCH|36.0%|0|30|0|80/89|0/6|—|
|NONE|models.asset_request|LINE|88.2%|0|30|0|80/89|0/6|—|
|NONE|services.asset_service|BRANCH|17.3%|23|7|0|68/188|14/80|—|
|NONE|services.asset_service|LINE|31.6%|23|7|0|68/188|14/80|—|
|NONE|terminal.asset_manager|BRANCH|42.9%|0|30|0|12/26|0/0|—|
|NONE|terminal.asset_manager|LINE|35.1%|0|30|0|12/26|0/0|—|

## Failure diagnosis

Standard replay yielded 92 passes, 268 strict expected failures and zero unexpected failures across 360 executions. The same seed produced overlapping methods across configurations. These counts are neither unique tests nor registration acceptance evidence. See generated_cases.csv for each execution. A separate --runxfail replay exposed the exceptions without changing the generated marks or promoting the diagnostic results to passes.

* The 120 terminal attempts failed during construction. Per configuration 29 supplied objects that could not serve as session mappings and one omitted user_id. They did not reach the menu.
* All 120 model attempts failed. Each configuration produced 18 validation errors, five attribute errors, five type errors and two Pydantic usage errors, including missing required fields and invalid keyword expansion.
* Each service configuration passed 23 tests and expected seven failures. Four attribute and three type errors included a complex type in place of a software request, calls to absent module attributes and malformed arguments to unrelated assignment functions. The generated suites exercise shared code outside registration. No valid registration defect was reproduced from these failures.

## Timeout diagnosis

The earlier large runs exceeded wrapper budgets. With bounded generation and default post-processing, run generation-20261215-123625-817772 still emitted 276 internal timeout warnings. In an instrumented BRANCH-only diagnostic with NONE assertions, 69 timeout events were observed across the three modules. All involved zero-statement candidates. Pynguin's execution.py computes the join budget as the smaller of the configured maximum and the per-statement allowance times candidate size. An empty candidate therefore gets zero seconds. The probe examined the grace-period join after the timeout decision. It does not explain every earlier wall-clock timeout.

Disabling post-processing removed all timeout warnings across the final 12 runs. It also changed generated cases. The earlier bounded run had 132 passes and 224 expected failures across 356 executions. The difference does not establish improved behavioural quality. No timeout was reclassified as a passed test.

## Separate manual checks

R-001 through R-008 use seed 0 to test case and whitespace changes to existing keys. R-009 uses seed 7095 for 24 mixed attempts and eight repeat submissions. It maintains an expected inventory and checks durable records, assignments and events. These nine unittest methods are separate from generated code. See workflow_traces.json and 14.
