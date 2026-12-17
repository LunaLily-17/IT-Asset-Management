# US-01 • Mutation testing

The baseline and eight separate variants ran against six manual oracles in disposable copies. Eight of eight selected non-equivalent faults were killed. This is a 100% score only for these chosen source changes. See mutants.csv for substitutions and detecting methods. IDs 1–5 change models/asset_request.py and 6–8 change services/asset_service.py.

The validator mutations cover identifier OR, physical details AND, VM comparison, unary negation deletion and repeated operands. The service mutants replace intersection by union, invert installation matching and substitute asset ID for the audit actor. M-005 verifies both channels, two kinds of duplicates, persisted dates, names of audit events and attribution. M-006 rejects absent identifiers. ABS and AOR are not applicable to the validator's non-arithmetic predicates.

The independent Pynguin mutation-based assertion runs are reported in 05. Bounded samples, expected failures and surviving mutants prevent inferring a complete mutation score. No production file was mutated in place.
