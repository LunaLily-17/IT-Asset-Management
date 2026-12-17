# Asset Manager testing standard • wkpk1

Start from the active GitHub issue and record the branch, base revision, acceptance criteria, business rules and differences from the reference. Preserve unrelated work and the reference tree. Identify changed, reused and shared functions before writing tests. Record the production path, class, function, conditions, loops, applicable methods and gaps. Scope all changes to one issue.

Keep independently runnable unittest modules in wkpk1/test/{blackbox,whitebox}/<technique>/test_usNN_<story>.py. Preserve pytest suites. Give each case a story ID, case ID, purpose, inputs, initial state, expected effect and executable assertions. Check disk, inventory and audit state on both success and rejection. Use temporary stores. Never commit databases, generated HTML, credentials, caches, environments or course materials.

Use equivalence classes, genuine boundaries, constrained TSL frames and isolated Pynguin RANDOM runs. Separate generated tests from manual checks. Show atomic conditions and feasible combinations, loop trip counts, statement and pure branch totals, and actual mutant detections. Derive symbolic guard trees, solve conditions and replay them. Concolic testing must negate observed predicates under their preceding constraints. Disclose bounds, unavailable tools, unexecuted cases and infeasible paths.

Keep the 15 numbered evidence files under docs/testing/issue-N. Record versioned commands, per-case outcomes and per-method coverage and gaps. Target all developed functions, all documented and passing cases, full reachable statements and branches, and at least 85% average relevant coverage. Report the observed figures even when below target. Use COMPLETED, PARTIALLY COMPLETED, NOT RUN, NOT APPLICABLE and FAILED. Run all regressions, verify roles and persistence, inspect Git status and wait for review before publishing.

Use `python scripts/run_story_tests.py --story N --focused` for ordinary tests with per-test coverage. Register each new story in `scripts/story_scope.py`. Focused runs skip research and external generation. Historical evidence reflects the run that produced it.
