"""Shared Asset Manager issue inventory. Roots include framework callbacks."""

import ast
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLES = {
    2: "Registration",
    4: "Search",
    5: "Allocation",
    6: "Transfer and return",
}
TECHNIQUES = dict(
    zip(
        "EP BV CP R C L S B M SE CO".split(),
        (
            "equivalence_partitioning boundary_value category_partition random_testing "
            "condition_testing loop_testing statement_testing branch_testing mutation_testing "
            "symbolic_execution concolic_testing"
        ).split(),
    )
)
RESEARCH = {"symbolic_execution", "concolic_testing"}
MENU = "terminal/asset_manager.py"
SERVICE = "services/asset_service.py"
LIFE = "services/asset_lifecycle_service.py"
UI = "terminal/ui.py"
DB = "database/db_json.py"
ROUTES = "routes/asset.py"
REQUEST = "models/asset_request.py"
SCHEMA = "models/asset_schema.py"
# Only story entry points, indirect dependencies and framework hooks need declaring.
# Direct local calls and nested validators are expanded automatically.
ROOTS = {
    2: {
        MENU: "AssetManagerMenu.register_hardware AssetManagerMenu.register_software",
        ROUTES: "create_asset",
        SERVICE: "get_asset",
        DB: "load_db save_db",
        REQUEST: "HardwareRegistrationRequest.validate_hardware",
        SCHEMA: "BaseAsset.to_dict HardwareAsset.to_dict utc_now",
    },
    4: {
        MENU: "AssetManagerMenu.list_assets AssetManagerMenu.search_assets AssetManagerMenu.view_asset",
        ROUTES: "get_assets get_asset_by_id",
    },
    5: {
        MENU: "AssetManagerMenu.assignment_menu AssetManagerMenu.assign AssetManagerMenu.current_assignment",
        ROUTES: "get_current_asset_manager create_asset_assignment get_asset_assignment",
        REQUEST: "AssetAssignmentRequest.validate_assignment_dates",
        SCHEMA: "AssetAssignment.to_dict",
        "database/seed.py": "seed",
        DB: "load_db",
    },
    6: {
        MENU: "AssetManagerMenu.assignment_menu AssetManagerMenu.record_return AssetManagerMenu.transfer",
        LIFE: "record_return transfer_asset",
        SCHEMA: "AssetAssignment.to_dict",
        "models/asset_lifecycle_schema.py": "AssetTransferRequest.check_dates",
        DB: "load_db",
    },
}
FUTURE = {
}


def definitions(tree, prefix=""):
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            name = prefix + node.name
            if not isinstance(node, ast.ClassDef):
                yield name, node
            yield from definitions(node, name + ".")


def inventory():
    files = {
        MENU,
        UI,
        SERVICE,
        LIFE,
        ROUTES,
        DB,
        REQUEST,
        SCHEMA,
        "services/audit_service.py",
        "database/seed.py",
        "models/asset_lifecycle_schema.py",
    }
    for pattern in ("services/*asset*.py", "models/asset*.py", "routes/asset*.py"):
        files.update(str(p.relative_to(ROOT)) for p in ROOT.glob(pattern))
    nodes, imports = {}, {}
    for file in sorted(files):
        if not (ROOT / file).exists():
            continue
        tree = ast.parse((ROOT / file).read_text())
        for name, node in definitions(tree):
            nodes[file, name] = node
        imports[file] = {}
        for imp in tree.body:
            if isinstance(imp, ast.ImportFrom):
                module = ("terminal." if imp.level else "") + (imp.module or "")
                for alias in imp.names:
                    imports[file][alias.asname or alias.name] = (
                        module + "." + alias.name
                    )
    return nodes, imports


NODES, IMPORTS = inventory()


def scope(issue):
    pending = [(f, name) for f, names in ROOTS[issue].items() for name in names.split()]
    if issue in FUTURE:
        pending += [
            (f, n)
            for f, n in NODES
            if any(w in n.lower() for w in FUTURE[issue].split())
        ]
    if not any(
        (f, n) in NODES
        and n
        not in {
            "AssetManagerMenu.lifecycle_menu",
            "AssetManagerMenu.assets_menu",
            "AssetManagerMenu._history_columns",
        }
        for f, n in pending
    ):
        return {}
    pending.extend(
        [(MENU, "AssetManagerMenu.run"), (MENU, "AssetManagerMenu.__init__")]
    )
    seen = set()
    while pending:
        file, name = pending.pop()
        if (file, name) in seen or (file, name) not in NODES:
            continue
        seen.add((file, name))
        for node in ast.walk(NODES[file, name]):
            if isinstance(node, ast.FunctionDef) and node is not NODES[file, name]:
                pending.append((file, name + "." + node.name))
            if not isinstance(node, (ast.Call, ast.keyword)):
                continue
            # Include callbacks passed by keyword (e.g. validate=page_size).
            expr = node.func if isinstance(node, ast.Call) else node.value
            ref = ast.unparse(expr)
            root, _, suffix = ref.partition(".")
            if root == "self":
                pending.append((file, name.split(".")[0] + "." + suffix))
            elif root in IMPORTS[file]:
                target = IMPORTS[file][root] + (("." + suffix) if suffix else "")
                mod, _, func = target.rpartition(".")
                pending.append((mod.replace(".", "/") + ".py", func))
            else:
                pending.append((file, ref))
    output = {}
    for file, name in sorted(seen):
        output.setdefault(file, []).append(name)
    return {f: " ".join(names) for f, names in output.items()}


STORIES = {i: (f"test_us{i-1:02d}_*.py", scope(i)) for i in TITLES}


def modules(issue):
    return sorted(
        p.relative_to(ROOT)
        for p in (ROOT / "wkpk1/test").glob("*/*/" + STORIES[issue][0])
    )


def fingerprint(issue, paths):
    files = set(map(Path, paths)) | set(map(Path, STORIES[issue][1]))
    for pattern in (
        "wkpk1/test/*.py",
        "wkpk1/test/whitebox/*.py",
        f"docs/testing/issue-{issue}/*.tsl",
        f"docs/testing/issue-{issue}/*.txt",
    ):
        files.update(p.relative_to(ROOT) for p in ROOT.glob(pattern))
    return {
        str(p): sha256((ROOT / p).read_bytes()).hexdigest()
        for p in sorted(files)
        if (ROOT / p).is_file()
    }
