# US-01 • Verification

Lecture 11 slides 191–192 assess black-box and white-box testing. Slides 192–194 assess research separately. Both refer to an 85% average coverage threshold. They do not prescribe a specific weighting or a statement-versus-branch formula. The interpretation here gives each technique one equal vote using the same 21-function denominator. Research is separate. Rounding occurs after aggregation.

|Technique|Tests|Pass|Fail|Skip|Statements|Pure branches|Missing branches|Partial|
|---|---:|---:|---:|---:|---|---|---:|---:|
|boundary_value|53|53|0|0|104/111 (93.7%)|24/28 (85.7%)|4|4|
|branch_testing|13|13|0|0|111/111 (100.0%)|28/28 (100.0%)|0|0|
|category_partition|15|15|0|0|104/111 (93.7%)|24/28 (85.7%)|4|4|
|concolic_testing|3|3|0|0|111/111 (100.0%)|28/28 (100.0%)|0|0|
|condition_testing|34|34|0|0|107/111 (96.4%)|27/28 (96.4%)|1|1|
|equivalence_partitioning|56|56|0|0|106/111 (95.5%)|26/28 (92.9%)|2|2|
|loop_testing|17|17|0|0|104/111 (93.7%)|25/28 (89.3%)|3|3|
|mutation_testing|6|6|0|0|104/111 (93.7%)|24/28 (85.7%)|4|4|
|random_testing|9|9|0|0|104/111 (93.7%)|24/28 (85.7%)|4|4|
|statement_testing|3|3|0|0|111/111 (100.0%)|26/28 (92.9%)|2|2|
|symbolic_execution|3|3|0|0|111/111 (100.0%)|28/28 (100.0%)|0|0|

|Equal-weight group|Methods|Mean statements|Mean pure branches|Mean combined opportunities|
|---|---:|---:|---:|---:|
|Black-box|4|94.14%|87.50%|92.81%|
|White-box excluding research|5|96.76%|92.86%|95.97%|
|Black-box and white-box|9|95.60%|90.48%|94.56%|
|Research|2|100.00%|100.00%|100.00%|
|All|11|96.40%|92.21%|95.55%|

## Interpretation

Each run measures 111 executable statement lines and 28 branch opportunities. Pure branch coverage divides taken opportunities by all opportunities. The combined column uses (covered lines + covered opportunities) / 139. A union counts each line or arc once across runs. The scoped union is 111/111 lines and 28/28 arcs. Whole-module union from union.json is 328/490 lines and 31/106 arcs, or 60.23% combined. These modules also contain other stories. No production lines were removed or excluded to raise the figures.

The earlier 11-method means were 74.20% statements and 68.51% pure branches. These are comparable only with the All row. The nine core technique row is the primary manual comparison. The 212 manual methods passed and have entries in 14. CP-015 has ten subtests. Solver paths are not counted as separate unittest methods. Random and mutation rows measure manual oracles. See 05 for actual generated runs, which are weaker. The rubric does not guarantee that averaging the manual suites alone determines a mark.

## Development comparison

FAILED regression gate. Git archive 19902de is the development base and branch HEAD. The same Python environment ran both revisions with separate temporary data. The target includes uncommitted work.

|Suite|Development|Current|Cause|
|---|---|---|---|
|tests|63 pass, 40 errors|96 pass, 12 errors|28 seed errors resolved. Both have 11 missing client fixtures and one failed main import.|
|wkpk1/test|Collection blocked|216 pass, 115 setup errors|The missing get_employee_return_information import remains. Deferring the import to client setup exposes dependent test IDs and permits independent tests.|
|wkpk1/test with asset router only|118 pass, 1 failure|330 pass, 1 failure|Same BR08 message mismatch. The test matches lowercase collection and the existing error starts with Collection.|

The diagnostic router replaces main only in a separate process. This does not verify full application startup. Counts overlap. No new failure was identified among comparable tests. Blocked tests remain unverified. No code in the employee feature or other role menus was changed. University Linux verification is NOT RUN.
