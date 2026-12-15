# US-01 • Lab 9 • Loop counts

Hardware iteration and software any() scan one collection. An instrumented values() counts entries yielded. Candidate equal to collection size means absent. Hits stop on the first, middle or final visit. Hardware also scans two fixed identifier slots per record. Zero and variable slot counts are infeasible for that tuple. The ID retry loop must draw at least once. Two deliberately occupied IDs precede a free ID. No business maximum exists. The shared menu loop is exercised by logout and multiple actions. There are no unstructured jumps in the registration methods.

|ID|Function|Inputs|Expected visits|Observed|
|---|---|---|---|---|
|US01-L-hardware-0-0|register_hardware|{'size': 0, 'candidate': 0}|0|0|
|US01-L-hardware-1-1|register_hardware|{'size': 1, 'candidate': 1}|1|1|
|US01-L-hardware-2-2|register_hardware|{'size': 2, 'candidate': 2}|2|2|
|US01-L-hardware-5-0|register_hardware|{'size': 5, 'candidate': 0}|1|1|
|US01-L-hardware-5-2|register_hardware|{'size': 5, 'candidate': 2}|3|3|
|US01-L-hardware-5-4|register_hardware|{'size': 5, 'candidate': 4}|5|5|
|US01-L-hardware-5-5|register_hardware|{'size': 5, 'candidate': 5}|5|5|
|US01-L-software-0-0|register_software|{'size': 0, 'candidate': 0}|0|0|
|US01-L-software-1-1|register_software|{'size': 1, 'candidate': 1}|1|1|
|US01-L-software-2-2|register_software|{'size': 2, 'candidate': 2}|2|2|
|US01-L-software-5-0|register_software|{'size': 5, 'candidate': 0}|1|1|
|US01-L-software-5-2|register_software|{'size': 5, 'candidate': 2}|3|3|
|US01-L-software-5-4|register_software|{'size': 5, 'candidate': 4}|5|5|
|US01-L-software-5-5|register_software|{'size': 5, 'candidate': 5}|5|5|

US01-L-015 asserted three draws successfully.

L-016 counts one menu prompt for immediate logout and six for five actions and logout. It checks cancellation, validation failure, repetition after duplicate rejection and both registration paths. L-017 uses malformed collections at the first and last declared position. The exception identifies where validation stopped. Internal trip counts for this collection scan were not directly measured.
