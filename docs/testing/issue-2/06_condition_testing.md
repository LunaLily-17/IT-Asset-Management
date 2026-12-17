# US-01 • Lab 9 • Hardware validation

C1 serial present, C2 alternate present, C3 physical, C4 manufacturer present, C5 model present. Decision one rejects when neither identifier exists. Decision two rejects physical assets missing either detail. All 2⁵ input vectors are constructible with optional fields. An earlier rejection or Python short circuit prevents some evaluations. A dash indicates a predicted skipped operand. The separate concolic trace records evaluations for the nine distinct paths. The dispatcher has mutually exclusive request types, so the pair true/true is infeasible. A successful first check skips the second. The unsupported object covers false/false.

|ID|C1–C5|Evaluated|Expected|Observed|
|---|---|---|---|---|
|US01-CT-001|00000|00---|ValidationError|ValidationError|
|US01-CT-002|00001|00---|ValidationError|ValidationError|
|US01-CT-003|00010|00---|ValidationError|ValidationError|
|US01-CT-004|00011|00---|ValidationError|ValidationError|
|US01-CT-005|00100|00---|ValidationError|ValidationError|
|US01-CT-006|00101|00---|ValidationError|ValidationError|
|US01-CT-007|00110|00---|ValidationError|ValidationError|
|US01-CT-008|00111|00---|ValidationError|ValidationError|
|US01-CT-009|01000|010--|registered|registered|
|US01-CT-010|01001|010--|registered|registered|
|US01-CT-011|01010|010--|registered|registered|
|US01-CT-012|01011|010--|registered|registered|
|US01-CT-013|01100|0110-|ValidationError|ValidationError|
|US01-CT-014|01101|0110-|ValidationError|ValidationError|
|US01-CT-015|01110|01110|ValidationError|ValidationError|
|US01-CT-016|01111|01111|registered|registered|
|US01-CT-017|10000|1-0--|registered|registered|
|US01-CT-018|10001|1-0--|registered|registered|
|US01-CT-019|10010|1-0--|registered|registered|
|US01-CT-020|10011|1-0--|registered|registered|
|US01-CT-021|10100|1-10-|ValidationError|ValidationError|
|US01-CT-022|10101|1-10-|ValidationError|ValidationError|
|US01-CT-023|10110|1-110|ValidationError|ValidationError|
|US01-CT-024|10111|1-111|registered|registered|
|US01-CT-025|11000|1-0--|registered|registered|
|US01-CT-026|11001|1-0--|registered|registered|
|US01-CT-027|11010|1-0--|registered|registered|
|US01-CT-028|11011|1-0--|registered|registered|
|US01-CT-029|11100|1-10-|ValidationError|ValidationError|
|US01-CT-030|11101|1-10-|ValidationError|ValidationError|
|US01-CT-031|11110|1-110|ValidationError|ValidationError|
|US01-CT-032|11111|1-111|registered|registered|

CT-033 checks the three feasible dispatch outcomes and presence and absence of normalized matches across identifier fields. CT-034 observes root validation short circuiting collection validation. These exercise additional decisions without claiming exhaustive combinations of all Python or library predicates.
