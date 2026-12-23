"""Flip one if-check at a time in a System Admin function (make it say the opposite)
and see whether the tests notice the change.

This is a helper script, not a test. It only reads the source code and runs the tests.
Results are printed, or saved to a file if SYSADMIN_EVIDENCE is set.
"""

import ast
import textwrap
import inspect
import io
import json
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import pytest

from services import auth_service as auth
from services.user_service import UserService

TARGETS = {
    20: (UserService, "_validate", "tj158/test"),
    25: (auth, "verify_password", "tj158/test"),
    26: (auth, "_record_wrong_password", "tj158/test"),
}


class NegateIfs(ast.NodeTransformer):
    def __init__(self, index):
        self.index = index
        self.seen = -1

    def visit_If(self, node):
        self.generic_visit(node)
        self.seen += 1
        if self.seen == self.index:
            node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
        return node


def mutants(function):
    source, start = inspect.getsourcelines(function)
    tree = ast.parse(textwrap.dedent("".join(source)))
    count = sum(isinstance(n, ast.If) for n in ast.walk(tree))
    for index in range(count):
        changed = NegateIfs(index)
        mutated = ast.fix_missing_locations(changed.visit(ast.parse(textwrap.dedent("".join(source)))))
        if_nodes = [n for n in ast.walk(tree) if isinstance(n, ast.If)]
        if_nodes.sort(key=lambda n: n.lineno)
        node = if_nodes[index]
        yield start + node.lineno - 1, ast.unparse(node.test), mutated


def run(story):
    owner, name, suite = TARGETS[story]
    function = getattr(owner, name)
    results = []
    for line, predicate, mutated in mutants(function):
        namespace = vars(inspect.getmodule(function)).copy()
        mutated.body[0].decorator_list = []
        exec(compile(mutated, "<guard mutant>", "exec"), namespace)
        with patch.object(owner, name, namespace[name]):
            with redirect_stdout(io.StringIO()):
                code = pytest.main(["-q", "-p", "no:cacheprovider", suite])
        results.append(dict(story=story, function=name, line=line, predicate=predicate,
                            result="KILLED" if code != 0 else "SURVIVED"))
    folder = os.getenv("SYSADMIN_EVIDENCE")
    if folder:
        Path(folder, f"guard-mutants-{story}.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    stories = sys.argv[1:] or TARGETS
    for number in stories:
        number = int(number)
        for row in run(number):
            print(row)
