"""Apply Pynguin's If negation to each production guard, one at a time."""

import ast
import csv
import inspect
import json
from pathlib import Path
from unittest.mock import patch

from pynguin.assertion.mutation_analysis.operators.logical import (
    ConditionalOperatorInsertion,
)
from pynguin.assertion.mutation_analysis.transformer import ParentNodeTransformer
import z3
from wkpk1.test.whitebox.paths import scenario, replay


def run(issue):
    docs = Path(f"docs/testing/issue-{issue}")
    traces = json.loads(
        (
            docs
            / (
                "symbolic_execution_guards.json"
                if issue == 2
                else "symbolic_execution.json"
            )
        ).read_text()
    )
    function, _, _, _, call = scenario(issue, *z3.Ints("x y"))
    module = inspect.getmodule(function)
    source, start = inspect.getsourcelines(function)
    tree = ParentNodeTransformer.create_ast("".join(source))
    with (docs / "guard-mutants.csv").open("w") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(
            [
                "ID",
                "function",
                "line",
                "operator",
                "predicate",
                "result",
                "detecting symbolic run numbers",
            ]
        )
        for mutation, mutant in ConditionalOperatorInsertion.mutate(tree, module):
            if not isinstance(mutation.node, ast.If):
                continue
            line = start + mutation.node.lineno - 1
            namespace = vars(module).copy()
            exec(
                compile(ast.fix_missing_locations(mutant), "<guard mutant>", "exec"),
                namespace,
            )
            replacement = namespace[function.__name__]
            detectors = []
            for index, row in enumerate(traces["runs"], 1):
                if "inputs" not in row:
                    continue
                with patch.object(module, function.__name__, replacement):
                    try:
                        actual = replay(issue, replacement, call, row["inputs"], [])[0]
                    except Exception as error:
                        actual = type(error).__name__
                if actual != row["expected"]:
                    detectors.append(index)
            writer.writerow(
                [
                    f"{issue}-G{line}",
                    function.__name__,
                    line,
                    mutation.operator.__name__,
                    ast.unparse(mutation.node.test),
                    "KILLED" if detectors else "SURVIVED",
                    detectors,
                ]
            )


if __name__ == "__main__":
    for number in (3, 7, 8, 9, 10, 2, 4):
        run(number)
