# Transfer and return decisions and experiments

## Classes and decisions

Start with an active E1 loan. Transfer closes it and opens exactly one E2 assignment. Return closes the current loan and writes status history. Good and Fair release the asset. Poor and Damaged put it under maintenance. Rejected operations and failed writes must leave disk and memory unchanged. Date offsets −1, 0 and +1 are relative to handover or transfer. Condition selections 0 and 5 require retry while 1 and 4 are valid. The [12 generated frames](custody.tsl) use [action constraints](custody.txt) to separate return conditions from transfer recipient classes.

The date validator checks due present, transfer present and due before transfer. F–– and TF– defer comparison. TTF accepts and TTT rejects. When the transfer date defaults, the service checks the resolved date. Recipient rejection order is same holder, missing employee, inactive employee. The same-holder test removes that directory record to check precedence. Return and transfer both reject a blank actor before lookup. History scans use 0, 1, 2 and 5 transfers. ID generation always attempts at least one candidate, with 0, 1, 2 or 4 forced collisions.

## Bounded research

[Symbolic execution](symbolic_execution.json) fixes the original date at 29 February 2024. Day and due are offsets from that date in −1 to 1. Move is 0 for return or 1 for transfer. These paths include the validator preceding the service, with successful replay checking persisted custody and audit events.

```text
move?
├─ no → day < 0?
│  ├─ yes → reject early return
│  └─ no → close loan
└─ yes → due < day?
   ├─ yes → reject due date
   └─ no → day < 0?
      ├─ yes → reject early transfer
      └─ no → due < 0?
         ├─ yes → UNSAT because due ≥ day ≥ 0
         └─ no → close old and open new loan
```

Five SAT leaves replayed. The final infeasibility check is a derived implication, not an additional production decision. Concrete tests cover missing dates, write failures and terminal interactions.

[Concolic execution](concolic_testing.json) starts with E2 (0) and observes actual lines in _check_transfer_target. Codes 1, 2 and 3 represent E1, a missing recipient and inactive E3. Z3 reversed nine prefixes. Repeated inputs share a replay, giving four observed paths including the seed. This model covers recipient decisions, not unconstrained Python or the whole terminal.

## Tool evidence

[Pynguin archive](pynguin.zip) includes the two seeded RANDOM runs per module with separate NONE and MUTATION_ANALYSIS outputs. Each mode replayed 14 passes and 46 expected failures. Of 120 generated methods, 90 lacked explicit assert or raises. Service replay reached three statements in _require_asset, two in transfer_asset and one each in validate_return and status_after_return. It missed record_return and the schema replay missed check_dates. The handwritten random sequence uses seed 605. Generated calls are excluded from the curated test counts.

CLI mutation analysis killed 2/12 evaluated service mutants and 0/10 schema mutants, with two skipped. Those figures describe whole modules. The separate scoped Pynguin experiment generated relational and connector replacements in six selected functions. [Initially](mutants-initial.csv) 14/15 were killed. Mutant 11 changed the service's less-than comparison to greater-than at line 189. Equal dates did not distinguish them. A new three-day positive interval asserts the receiving employee and persisted due date. [Final replay](mutants.csv) killed 15/15. No manually seeded mutants were counted.
