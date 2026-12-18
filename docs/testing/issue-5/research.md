# Allocation decisions and experiments

The shared inventory contains hardware and software, active E1/E2 and inactive E3. The default start is 29 February 2024. Rejections in the shared helper compare both memory and file bytes. Terminal tests use scripted stdin, including interactive EOF. Injected clock rollover, UUID collisions and failed writes reproduce otherwise unreliable conditions. A closed or missing assignment and a live assignment form separate lookup classes. Date and length boundaries use offsets −1, 0 and +1. Text limits are 500 and 2,000 characters. All 15 allocation frames come from [allocation.txt](allocation.txt), including the missing-asset error frame.

## Decisions and research

For the OR guard in `assign_asset`, columns are unavailable status, existing employee link and active record. T––, FT– and FFT reject. FFF accepts. A dash means the following read is skipped. Empty identity stops before stripping, whitespace fails after stripping. Missing and inactive employees reject separately. In the active-record loop, a different asset skips the status comparison. Tests record visited indices for empty, one, two and five rows, including early return and miss. The collection lookup always starts with hardware, so zero collection visits cannot occur.

[Symbolic execution](symbolic_execution.json) bounds the explicit start date and uses delta = due − start in days. The optional due flag ranges over 0 and 1, delta over −1 to 1. The validator runs before service execution.

```text
due supplied?
├─ no → persist without due date
└─ yes → delta < 0?
   ├─ yes → reject at validation
   └─ no → delta < 0 at service with same start?
      ├─ yes → UNSAT
      └─ no → persist
```

Three SAT models replayed. The UNSAT leaf assumes an unchanged explicit date. The separate clock rollover test changes the implicit start between validation and writing and observes HTTP 422.

[Concolic execution](concolic_testing.json) starts at 0 (valid). Values 1–5 change one precondition to blank actor, unknown asset, missing employee, inactive employee or unavailable status. Each rejecting guard terminates that path. Python 3.12 line events show which raise statements ran. Z3 reversed 20 prefixes and replayed six distinct inputs, including the seed. This is a bounded model of the ordered decisions, not a general symbolic interpreter. Shared helpers, API and UI paths are measured by concrete tests. Recheck observed line numbers when production changes.

## Generation review

Pynguin 0.48.0 RANDOM seed 0 ran on disposable copies of services.asset_service and models.asset_request. Each module had two 30-test outputs, NONE and MUTATION_ANALYSIS. Each mode replayed 20 passes and 40 expected failures. Across both modes 112 of 120 methods lacked an explicit assert or raises. The service replay reached 6 statements in assign_asset, 2 in find_active_assignment, 4 each in find_assignment_asset and get_current_asset_assignment, and 5 in list_assets. The model replay missed validate_assignment_dates. Module-level discoveries can involve other stories. No generated outcomes are counted in the 83 curated tests.

The bounded CLI mutation run killed 0 of 11 evaluated service mutants and 7 of 7 model mutants, with 6 skipped overall. The separate Pynguin FirstOrderMutator experiment used all relational and connector replacements emitted for four scoped service functions. The unmutated suite passed and 19/19 mutants were killed. Each child loaded one generated function in memory. This score applies only to the selected operators and functions. The archive contains original generated sources, statistics, logs, JUnit and coverage JSON. Local paths and hostnames in logs are normalised. Treat generated sources as untrusted until reviewed.
