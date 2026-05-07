#!/usr/bin/env python3
"""
Deterministic code metrics comparator for the spec-convergence pipeline.

Usage:
    python comparator.py \
        --impl-dir implementations/ \
        --config config/convergence.md \
        --output reports/convergence_report_1.md \
        --iteration 1

Output:
    - Writes raw metrics table to --output (Markdown)
    - Prints JSON metrics to stdout for agent consumption
"""

import argparse
import ast
import json
import os
import platform
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime


# ---------------------------------------------------------------------------
# Config parsing
# ---------------------------------------------------------------------------

def parse_config(config_path: str) -> dict:
    """
    Parse convergence.md thresholds.
    Looks for pattern:
        ### key_name
        Value: <number>
    """
    config = {}
    text = Path(config_path).read_text()
    pattern = re.compile(r"###\s+(\w+)\s*\nValue:\s*([\d.]+)", re.MULTILINE)
    for match in pattern.finditer(text):
        key = match.group(1)
        value = float(match.group(2))
        config[key] = value
    return config


# ---------------------------------------------------------------------------
# Language detection and invocation
# ---------------------------------------------------------------------------

def detect_language(coder_dir: Path) -> str:
    """
    Detect the primary programming language of a coder's implementation.
    Checks for entry points and file extensions in priority order.
    Add new language support here incrementally as needed.
    """
    # Go: check for go.mod (canonical marker for Go modules)
    if (coder_dir / "go.mod").exists():
        return "go"
    go_count = sum(1 for _ in coder_dir.rglob("*.go"))
    if go_count > 0:
        return "go"
    # Python: check for canonical entry point first
    if (coder_dir / "expense_tracker.py").exists():
        return "python"
    py_count = sum(1 for _ in coder_dir.rglob("*.py"))
    if py_count > 0:
        return "python"
    # Rust
    rs_count = sum(1 for _ in coder_dir.rglob("*.rs"))
    if rs_count > 0:
        return "rust"  # not yet fully supported
    return "unknown"


def _go_available() -> bool:
    """Return True if the 'go' binary is available in PATH."""
    try:
        result = subprocess.run(
            ["go", "version"],
            capture_output=True,
            timeout=10,
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _build_go_binary(coder_dir: Path) -> Path | None:
    """
    Build the Go binary for a coder implementation.
    Returns the path to the built binary, or None on failure.
    The binary is placed in coder_dir/build/ to keep all artifacts within the
    coder's workspace (gitignored) and away from source files.
    """
    # Resolve to absolute path so the -o flag remains valid when cwd changes.
    coder_dir = coder_dir.resolve()
    binary_name = "expense-tracker-bin"
    if platform.system() == "Windows":
        binary_name += ".exe"
    # Place the binary in a dedicated build/ subdirectory within the coder workspace.
    build_dir = coder_dir / "build"
    build_dir.mkdir(exist_ok=True)
    binary_path = build_dir / binary_name

    # Find the main package: prefer cmd/expense-tracker/, fall back to coder_dir root
    main_dirs = []
    cmd_entry = coder_dir / "cmd" / "expense-tracker"
    if (cmd_entry / "main.go").exists():
        main_dirs.append(cmd_entry)
    if (coder_dir / "main.go").exists():
        main_dirs.append(coder_dir)
    # Also search one level under cmd/
    cmd_dir = coder_dir / "cmd"
    if cmd_dir.is_dir():
        for child in cmd_dir.iterdir():
            if child.is_dir() and (child / "main.go").exists() and child not in main_dirs:
                main_dirs.append(child)

    if not main_dirs:
        return None

    for main_dir in main_dirs:
        try:
            result = subprocess.run(
                ["go", "build", "-o", str(binary_path), "."],
                capture_output=True,
                text=True,
                cwd=str(main_dir),
                timeout=120,
            )
            if result.returncode == 0 and binary_path.exists():
                return binary_path
        except (subprocess.TimeoutExpired, FileNotFoundError):
            continue

    return None


# Cache for built Go binaries within a single comparator run.
_go_binary_cache: dict[Path, Path | None] = {}


# ---------------------------------------------------------------------------
# Build and unit-test validation
# ---------------------------------------------------------------------------

def run_build(coder_dir: Path, language: str) -> dict:
    """
    Build the coder's project using the idiomatic toolchain for the language.
    Returns a dict with keys: passed (bool), command (str), output (str).
    Build artifacts are written to coder_dir/build/.
    """
    coder_dir = coder_dir.resolve()
    build_dir = coder_dir / "build"
    build_dir.mkdir(exist_ok=True)

    if language == "go":
        binary_name = "expense-tracker-bin"
        if platform.system() == "Windows":
            binary_name += ".exe"
        binary_path = build_dir / binary_name

        # Find the main package entry point
        cmd_entry = coder_dir / "cmd" / "expense-tracker"
        if (cmd_entry / "main.go").exists():
            main_pkg = "./cmd/expense-tracker/"
            cwd = coder_dir
        elif (coder_dir / "main.go").exists():
            main_pkg = "."
            cwd = coder_dir
        else:
            # Search one level under cmd/
            main_pkg = None
            cmd_dir = coder_dir / "cmd"
            if cmd_dir.is_dir():
                for child in cmd_dir.iterdir():
                    if child.is_dir() and (child / "main.go").exists():
                        main_pkg = f"./cmd/{child.name}/"
                        cwd = coder_dir
                        break
            if main_pkg is None:
                return {"passed": False, "command": "go build", "output": "No main package found"}

        command = f"go build -o build/{binary_name} {main_pkg}"
        try:
            result = subprocess.run(
                ["go", "build", "-o", str(binary_path), main_pkg],
                capture_output=True, text=True, cwd=str(cwd), timeout=120,
            )
            passed = result.returncode == 0 and binary_path.exists()
            output = (result.stdout + result.stderr).strip()
            return {"passed": passed, "command": command, "output": output or "(no output)"}
        except subprocess.TimeoutExpired:
            return {"passed": False, "command": command, "output": "Build timed out after 120s"}
        except FileNotFoundError:
            return {"passed": False, "command": command, "output": "go toolchain not found in PATH"}

    elif language == "python":
        # Python has no build step — just verify the entry point exists
        entry = next(
            (f for f in [coder_dir / "expense_tracker.py", coder_dir / "main.py"] if f.exists()),
            None,
        )
        if entry:
            return {"passed": True, "command": "(no build step for Python)", "output": f"Entry point: {entry.name}"}
        return {"passed": False, "command": "(no build step for Python)", "output": "No Python entry point found"}

    else:
        return {"passed": False, "command": "(unknown language)", "output": f"Build not supported for language: {language}"}


def run_unit_tests(coder_dir: Path, language: str) -> dict:
    """
    Run the project's unit test suite using the idiomatic test command for the language.
    Returns a dict with keys: passed (bool), command (str), output (str), test_count (int).
    """
    coder_dir = coder_dir.resolve()

    if language == "go":
        command = "go test ./..."
        try:
            result = subprocess.run(
                ["go", "test", "./..."],
                capture_output=True, text=True, cwd=str(coder_dir), timeout=120,
            )
            passed = result.returncode == 0
            output = (result.stdout + result.stderr).strip()
            # Count test functions from output (lines starting with "--- PASS" or "--- FAIL")
            test_count = output.count("--- PASS:") + output.count("--- FAIL:")
            return {"passed": passed, "command": command, "output": output, "test_count": test_count}
        except subprocess.TimeoutExpired:
            return {"passed": False, "command": command, "output": "Tests timed out after 120s", "test_count": 0}
        except FileNotFoundError:
            return {"passed": False, "command": command, "output": "go toolchain not found in PATH", "test_count": 0}

    elif language == "python":
        command = "python -m unittest discover"
        try:
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover"],
                capture_output=True, text=True, cwd=str(coder_dir), timeout=120,
            )
            passed = result.returncode == 0
            output = (result.stdout + result.stderr).strip()
            # Crude count from unittest summary line e.g. "Ran 15 tests"
            m = re.search(r"Ran (\d+) test", output)
            test_count = int(m.group(1)) if m else 0
            return {"passed": passed, "command": command, "output": output, "test_count": test_count}
        except subprocess.TimeoutExpired:
            return {"passed": False, "command": command, "output": "Tests timed out after 120s", "test_count": 0}
        except FileNotFoundError:
            return {"passed": False, "command": command, "output": "python not found in PATH", "test_count": 0}

    else:
        return {"passed": False, "command": "(unknown language)", "output": f"Tests not supported for language: {language}", "test_count": 0}


def run_smoke_tests(binary_path: Path) -> dict:
    """
    Run a minimal set of smoke tests against the built binary to confirm it executes correctly.
    Returns a dict with keys: passed (bool), results (list of {cmd, exit_code, passed}).
    The binary is invoked in an isolated temp HOME so it doesn't write to the real user home.
    """
    if binary_path is None or not binary_path.exists():
        return {"passed": False, "results": [{"cmd": "(binary missing)", "exit_code": -1, "passed": False}]}

    smoke_cases = [
        # (args, expected_exit_code)
        (["help"],      0),
        (["--help"],    0),
        ([],            0),
        (["list"],      0),
        (["summary"],   0),
        (["unknown"],   1),
    ]

    results = []
    with tempfile.TemporaryDirectory() as tmpdir:
        env = os.environ.copy()
        env["HOME"] = tmpdir
        env["APPDATA"] = tmpdir
        env["USERPROFILE"] = tmpdir

        for args, expected_exit in smoke_cases:
            cmd_str = str(binary_path.name) + (" " + " ".join(args) if args else "")
            try:
                r = subprocess.run(
                    [str(binary_path)] + args,
                    capture_output=True, text=True, env=env, timeout=10,
                )
                ok = r.returncode == expected_exit
                results.append({"cmd": cmd_str, "exit_code": r.returncode, "expected": expected_exit, "passed": ok})
            except subprocess.TimeoutExpired:
                results.append({"cmd": cmd_str, "exit_code": -1, "expected": expected_exit, "passed": False, "error": "timeout"})
            except Exception as e:
                results.append({"cmd": cmd_str, "exit_code": -1, "expected": expected_exit, "passed": False, "error": str(e)})

    overall = all(r["passed"] for r in results)
    return {"passed": overall, "results": results}


def build_test_table(build_results: dict, test_results: dict, smoke_results: dict) -> str:
    """Render the build/test/smoke results as a Markdown table for the report."""
    rows = []
    for cid in sorted(build_results):
        b = build_results[cid]
        t = test_results[cid]
        s = smoke_results[cid]
        b_status = "✅" if b["passed"] else "❌"
        t_status = f"✅ ({t['test_count']} tests)" if t["passed"] else f"❌ ({t['test_count']} tests)"
        s_status = "✅" if s["passed"] else "❌"
        rows.append(f"| {cid} | {b_status} `{b['command']}` | {t_status} | {s_status} |")

    header = (
        "| Coder | Build | Unit Tests | Smoke Tests |\n"
        "|-------|-------|------------|-------------|"
    )
    return header + "\n" + "\n".join(rows)


def get_invoke_command(coder_dir: Path, language: str) -> list | None:
    """
    Return the subprocess command list to invoke the CLI entry point.
    Returns None if the language is not yet supported or cannot be built.
    For Go, checks go availability but defers actual build to sandbox execution.
    """
    if language == "python":
        entry = coder_dir / "expense_tracker.py"
        if entry.exists():
            # Use just the filename — subprocess cwd is set to coder_dir,
            # so a relative name resolves correctly without path doubling.
            return [sys.executable, "expense_tracker.py"]
        # Search for alternative Python entry points
        for candidate in ["main.py", "app.py", "cli.py"]:
            if (coder_dir / candidate).exists():
                return [sys.executable, candidate]

    if language == "go":
        # Check Go availability without building yet.
        # The actual binary path is determined on first sandbox invocation.
        if _go_available():
            return ["__go_build__"]  # sentinel; resolved on first use
        return None

    # Rust and other languages not yet supported for sandbox execution.
    return None


# ---------------------------------------------------------------------------
# Go AST metrics via go_metrics.go
# ---------------------------------------------------------------------------

def _go_metrics_script() -> Path | None:
    """Return the path to go_metrics.go if it exists alongside this script."""
    script = Path(__file__).parent / "go_metrics.go"
    return script if script.exists() else None


# Per-run cache: coder_dir -> parsed metrics dict | None
_go_metrics_cache: dict[Path, dict | None] = {}


def run_go_metrics(coder_dir: Path) -> dict | None:
    """
    Run go_metrics.go on a Go implementation directory and return the parsed
    metrics dict. Results are cached so the script runs at most once per coder.
    Returns None if go_metrics.go is missing, Go is unavailable, or parsing fails.
    """
    if coder_dir in _go_metrics_cache:
        return _go_metrics_cache[coder_dir]

    script = _go_metrics_script()
    if script is None:
        _go_metrics_cache[coder_dir] = None
        return None

    try:
        result = subprocess.run(
            ["go", "run", str(script), str(coder_dir)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode == 0 and result.stdout.strip():
            parsed = json.loads(result.stdout)
            if "error" not in parsed or not parsed["error"]:
                _go_metrics_cache[coder_dir] = parsed
                return parsed
            print(
                f"[go_metrics] error for {coder_dir.name}: {parsed.get('error')}",
                file=sys.stderr,
            )
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError, ValueError) as e:
        print(f"[go_metrics] failed for {coder_dir.name}: {e}", file=sys.stderr)

    _go_metrics_cache[coder_dir] = None
    return None


# ---------------------------------------------------------------------------
# File collection
# ---------------------------------------------------------------------------

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
    ".pdf", ".zip", ".tar", ".gz", ".bz2", ".xz",
    ".exe", ".bin", ".so", ".dylib", ".dll",
    ".pyc", ".class", ".o", ".a",
    ".db", ".sqlite", ".lock",
}

IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache", "build"}

# Directories that contain test files — excluded from structural/behavioral metrics
TEST_DIRS = {"tests", "test", "spec", "specs", "__tests__"}


def is_test_file(path: Path) -> bool:
    """
    Return True if the file is a test file that should be excluded from
    structural/behavioral metrics (LOC, class count, method count,
    cyclomatic complexity, API surface, UI text).

    A file is a test file if:
    - It lives inside a directory named in TEST_DIRS (at any depth), OR
    - Its filename matches: test_*.py, *_test.py, *_spec.py, spec_*.py (Python)
    - Its filename matches: *_test.go (Go standard convention)
    """
    parts = path.parts
    for part in parts[:-1]:  # directory components only
        if part.lower() in TEST_DIRS:
            return True
    name = path.name.lower()
    # Go: _test.go suffix is the standard test file naming convention
    if name.endswith("_test.go"):
        return True
    # Python
    if (
        name.startswith("test_")
        or name.endswith("_test.py")
        or name.endswith("_spec.py")
        or name.startswith("spec_")
        or name in ("tests.py", "test.py")
    ):
        return True
    return False


def collect_source_files(coder_dir: Path) -> list:
    """Return all non-binary, non-hidden source files under coder_dir."""
    files = []
    for path in coder_dir.rglob("*"):
        if path.is_file():
            parts = path.parts
            if any(part.startswith(".") or part in IGNORED_DIRS for part in parts):
                continue
            if path.suffix.lower() in BINARY_EXTENSIONS:
                continue
            files.append(path)
    return files


def collect_non_test_files(coder_dir: Path) -> list:
    """Return source files excluding test files. Used for structural/behavioral metrics."""
    return [f for f in collect_source_files(coder_dir) if not is_test_file(f)]


# ---------------------------------------------------------------------------
# LOC measurement
# ---------------------------------------------------------------------------

def is_comment_line(line: str, in_block_comment: bool) -> tuple:
    """
    Heuristic: detect comment lines across common languages.
    Returns (is_comment, updated_in_block_comment).
    """
    stripped = line.strip()

    if in_block_comment:
        if "*/" in stripped:
            return True, False
        return True, True
    if stripped.startswith("/*"):
        if "*/" in stripped[2:]:
            return True, False
        return True, True

    comment_prefixes = ("//", "#", "--", ";", "<!--", "%", "'''", '"""')
    if any(stripped.startswith(p) for p in comment_prefixes):
        return True, False

    return False, False


def measure_loc(files: list) -> int:
    """Count non-blank, non-comment lines across all files."""
    total = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        in_block = False
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            is_comment, in_block = is_comment_line(line, in_block)
            if not is_comment:
                total += 1
    return total


# ---------------------------------------------------------------------------
# Class count — AST-based for Python, pattern-based fallback for others
# ---------------------------------------------------------------------------

def _measure_class_count_python(files: list) -> int:
    """
    AST-based class count for Python files.
    Counts all ClassDef nodes at any nesting level.
    Never uses text search or regex on source code.
    """
    count = 0
    for path in files:
        if path.suffix != ".py":
            continue
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source)
        except Exception:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                count += 1
    return count


# Non-Python languages: pattern-based (no AST support yet — add incrementally)
_CLASS_PATTERN_NOPYTHON = re.compile(
    r"^\s*(struct|interface|type\s+\w+\s+struct|object|record|enum|trait|protocol)\s+\w*",
    re.MULTILINE,
)


def measure_class_count(files: list, coder_dir: Path | None = None) -> int:
    """
    Count class/struct/type definitions.
    Uses Python AST for Python files (accurate, no false positives from strings/comments).
    Uses go_metrics.go AST for Go files (accurate, deterministic).
    Falls back to conservative pattern matching for other languages.
    """
    py_files = [f for f in files if f.suffix == ".py"]
    if py_files:
        return _measure_class_count_python(files)

    go_files = [f for f in files if f.suffix == ".go"]
    if go_files and coder_dir is not None:
        metrics = run_go_metrics(coder_dir)
        if metrics is not None:
            return metrics.get("struct_count", 0)
        # Fallback: regex-based struct counting for Go
        count = 0
        for path in go_files:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            count += len(_CLASS_PATTERN_NOPYTHON.findall(text))
        return count

    # Other languages: conservative pattern fallback
    total = 0
    for path in [f for f in files if f.suffix not in (".py", ".go")]:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        total += len(_CLASS_PATTERN_NOPYTHON.findall(text))
    return total


# ---------------------------------------------------------------------------
# Function/method count and cyclomatic complexity via lizard
# ---------------------------------------------------------------------------

def measure_with_lizard(files: list, coder_dir: Path | None = None) -> dict:
    """
    Use lizard for function-level metrics if available.
    Falls back to AST-based counting for Python/Go if lizard is not installed.
    Returns: { functions: [{ name, complexity, loc }], mean_complexity, function_count }
    """
    try:
        import lizard  # type: ignore
    except ImportError:
        return _measure_functions_ast_fallback(files, coder_dir)

    functions = []
    for path in files:
        try:
            result = lizard.analyze_file(str(path))
            for fn in result.function_list:
                functions.append({
                    "name": fn.name,
                    "complexity": fn.cyclomatic_complexity,
                    "loc": fn.nloc,
                    "file": str(path),
                })
        except Exception:
            continue

    if not functions:
        return {"functions": [], "mean_complexity": 0.0, "function_count": 0}

    complexities = [f["complexity"] for f in functions]
    return {
        "functions": functions,
        "mean_complexity": statistics.mean(complexities),
        "function_count": len(functions),
    }


def _measure_functions_ast_fallback(files: list, coder_dir: Path | None = None) -> dict:
    """
    AST-based function counting when lizard is unavailable.
    Uses Python AST for Python files.
    Uses go_metrics.go for Go files (provides both count and mean complexity).
    """
    py_files = [f for f in files if f.suffix == ".py"]
    if py_files:
        count = 0
        for path in py_files:
            try:
                source = path.read_text(encoding="utf-8", errors="replace")
                tree = ast.parse(source)
            except Exception:
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    count += 1
        return {
            "functions": [],
            "mean_complexity": 0.0,
            "function_count": count,
            "note": "lizard not available; Python AST fallback (no complexity)",
        }

    go_files = [f for f in files if f.suffix == ".go"]
    if go_files and coder_dir is not None:
        metrics = run_go_metrics(coder_dir)
        if metrics is not None:
            return {
                "functions": [],
                "mean_complexity": metrics.get("mean_complexity", 0.0),
                "function_count": metrics.get("function_count", 0),
                "note": "go_metrics.go AST fallback",
            }

    return {
        "functions": [],
        "mean_complexity": 0.0,
        "function_count": 0,
        "note": "lizard not available; no AST fallback for this language",
    }


# ---------------------------------------------------------------------------
# API surface extraction — AST-based for Python, pattern-based for others
# ---------------------------------------------------------------------------

def _extract_api_surface_python(files: list) -> set:
    """
    AST-based extraction of public API from Python files.
    Public = module-level def/class not starting with '_',
    plus non-underscore methods within public classes.
    This is deterministic and follows standard Python convention.
    """
    names = set()
    for path in files:
        if path.suffix != ".py":
            continue
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source)
        except Exception:
            continue
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_"):
                    names.add(node.name)
            elif isinstance(node, ast.ClassDef):
                if not node.name.startswith("_"):
                    names.add(node.name)
                    for item in ast.iter_child_nodes(node):
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            if not item.name.startswith("_"):
                                names.add(item.name)
    return names


def _extract_api_surface_nopython(files: list) -> set:
    """
    Pattern-based API extraction for typed languages.
    Used only for non-Python files until AST support is added for those languages.
    - Go: exported (capital first letter) functions/methods
    - Rust: pub fn
    - Java/C#: public modifier
    - TypeScript/JS: export keyword
    """
    names = set()
    for path in files:
        if path.suffix == ".py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        # Go: exported func/method (capital first letter)
        for m in re.finditer(r"^(?:func)\s+\([^)]+\)\s+([A-Z][a-zA-Z0-9_]*)\s*[\(<]", text, re.MULTILINE):
            names.add(m.group(1))
        for m in re.finditer(r"^func\s+([A-Z][a-zA-Z0-9_]*)\s*[\(<]", text, re.MULTILINE):
            names.add(m.group(1))
        # Rust: pub fn
        for m in re.finditer(r"pub\s+fn\s+([a-zA-Z][a-zA-Z0-9_]*)\s*[\(<]", text, re.MULTILINE):
            names.add(m.group(1))
        # Java/C#: public Type methodName(
        for m in re.finditer(r"public\s+\w[\w<>\[\]]*\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(", text, re.MULTILINE):
            names.add(m.group(1))
        # TypeScript/JS: export function/const
        for m in re.finditer(r"export\s+(?:function|const|async function)\s+([a-zA-Z][a-zA-Z0-9_]*)", text, re.MULTILINE):
            names.add(m.group(1))
    return names


def extract_api_surface(files: list, coder_dir: Path | None = None) -> set:
    """
    Extract public API surface using language-appropriate deterministic method.
    - Python: AST-based (accurate)
    - Go: go_metrics.go AST-based (accurate exported names), fallback to regex
    - Other: pattern-based
    """
    py_files = [f for f in files if f.suffix == ".py"]
    if py_files:
        return _extract_api_surface_python(files)

    go_files = [f for f in files if f.suffix == ".go"]
    if go_files and coder_dir is not None:
        metrics = run_go_metrics(coder_dir)
        if metrics is not None and "exported_names" in metrics:
            return set(metrics["exported_names"])
        # Fallback to regex-based Go extraction
        return _extract_api_surface_nopython(files)

    return _extract_api_surface_nopython(files)


# ---------------------------------------------------------------------------
# UI text similarity — sandbox execution approach
# ---------------------------------------------------------------------------

# Canonical command sequences that exercise all major CLI code paths.
# State carries across commands within a single coder run (same temp HOME dir).
# Ordering matters: build state first, then exercise it, then clean up.
_SANDBOX_COMMANDS = [
    [],                                    # no args → help/usage
    ["help"],                              # help command
    ["--help"],                            # --help alias
    ["-h"],                                # -h alias
    ["list"],                              # empty list
    ["summary"],                           # empty summary
    ["add", "Coffee", "3.50"],            # add first expense (ID will be 1)
    ["list"],                              # list with one item
    ["summary"],                           # summary with one item
    ["add", "Office lunch", "12.00"],     # add second expense (ID will be 2)
    ["list"],                              # list with two items
    ["summary"],                           # summary with two items
    ["remove", "1"],                      # remove by valid ID
    ["list"],                              # list after removal (one item)
    ["summary"],                           # summary after removal
    ["remove", "999"],                    # ID not found error
    ["add"],                               # missing args error
    ["remove"],                           # missing id error
    ["add", "Test", "abc"],               # non-numeric amount error
    ["add", "Test", "0"],                 # zero amount error
    ["add", "Test", "-5.00"],            # negative amount error
    ["add", "  ", "3.50"],              # empty description error
    ["remove", "abc"],                   # non-integer ID error
    ["remove", "-1"],                    # non-positive ID error
    ["unknowncmd"],                      # unknown command error
    ["add", "Test", "10.999"],           # too many decimal places
]


def _normalize_ui_line(line: str) -> str:
    """
    Normalize a line of CLI output for cross-coder comparison.
    Replaces variable parts (dates, IDs, amounts) with placeholders,
    then collapses whitespace so column-alignment differences don't affect similarity.
    """
    line = line.strip()
    if not line:
        return ""
    # Replace ISO dates first (YYYY-MM-DD) before integer normalization
    line = re.sub(r'\b\d{4}-\d{2}-\d{2}\b', '{DATE}', line)
    # Replace decimal numbers (monetary amounts like 3.50, 12.00)
    line = re.sub(r'\b\d+\.\d+\b', '{N}', line)
    # Replace standalone integers (IDs, years, etc.)
    line = re.sub(r'\b\d+\b', '{N}', line)
    # Collapse all whitespace sequences to single space (normalizes table padding)
    line = re.sub(r'\s+', ' ', line).strip()
    return line


def capture_ui_text_from_sandbox(coder_dir: Path) -> tuple:
    """
    Run the implementation with canonical test commands in an isolated temp directory.
    Captures all stdout and stderr output lines, normalizes them, and returns:
    - (set of normalized output lines, method used: 'sandbox' or 'static_fallback')

    The sandbox uses a temporary HOME/APPDATA directory so the expense tracker's
    data files are isolated from the real user home and from other coders.

    For Go: builds the binary once (cached), then invokes it for each test command.
    """
    language = detect_language(coder_dir)
    invoke_cmd = get_invoke_command(coder_dir, language)

    if invoke_cmd is None:
        non_test_files = collect_non_test_files(coder_dir)
        strings = _extract_ui_text_static(non_test_files, language)
        return strings, f"static_fallback ({language})"

    # For Go: resolve the __go_build__ sentinel to an actual binary path.
    if invoke_cmd == ["__go_build__"]:
        if coder_dir not in _go_binary_cache:
            print(f"[comparator] Building Go binary for {coder_dir.name}...", file=sys.stderr)
            binary = _build_go_binary(coder_dir)
            _go_binary_cache[coder_dir] = binary
            if binary:
                print(f"[comparator] Go build succeeded: {binary}", file=sys.stderr)
            else:
                print(f"[comparator] Go build FAILED for {coder_dir.name}", file=sys.stderr)
        resolved_binary = _go_binary_cache.get(coder_dir)
        if resolved_binary is None:
            non_test_files = collect_non_test_files(coder_dir)
            strings = _extract_ui_text_static(non_test_files, language)
            return strings, f"static_fallback (go build failed)"
        invoke_cmd = [str(resolved_binary)]

    output_lines = set()
    sandbox_errors = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        env = os.environ.copy()
        # Isolate data storage: override platform home dir env vars
        env["HOME"] = tmpdir
        env["APPDATA"] = tmpdir
        env["USERPROFILE"] = tmpdir

        for cmd_args in _SANDBOX_COMMANDS:
            full_cmd = invoke_cmd + cmd_args
            try:
                result = subprocess.run(
                    full_cmd,
                    capture_output=True,
                    text=True,
                    env=env,
                    cwd=str(coder_dir),
                    timeout=15,
                )
                for line in result.stdout.splitlines():
                    normalized = _normalize_ui_line(line)
                    if normalized and len(normalized) >= 3:
                        output_lines.add(normalized)
                for line in result.stderr.splitlines():
                    normalized = _normalize_ui_line(line)
                    if normalized and len(normalized) >= 3:
                        output_lines.add(normalized)
            except subprocess.TimeoutExpired:
                sandbox_errors += 1
            except Exception:
                sandbox_errors += 1

    return output_lines, f"sandbox ({language}, {sandbox_errors} cmd errors)"


# Static fallback helpers — used only when sandbox is not available for a language

_CLI_KEYWORDS = frozenset([
    "usage:", "error:", "successfully", "no expense",
    "no data", "recorded.", "summarize", "removed",
    "added", "(id:", "expense-tracker", "must be",
    "must not", "not found", "invalid", "positive integer",
    "greater than zero", "not be empty", "not a number",
])


def _extract_ui_text_python_static(files: list) -> set:
    """
    AST-based UI string extraction for Python files.
    Used only as fallback when sandbox execution is unavailable.
    Finds string literals that look like user-facing CLI messages.
    """
    strings = set()
    for path in files:
        if path.suffix != ".py":
            continue
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source)
        except Exception:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                s = node.value
                if len(s.strip()) < 5:
                    continue
                lower = s.lower()
                if any(kw in lower for kw in _CLI_KEYWORDS):
                    normalized = _normalize_ui_line(s)
                    if normalized:
                        strings.add(normalized)
    return strings


def _extract_ui_text_static(files: list, language: str) -> set:
    """
    Static analysis fallback for extracting UI text strings.
    AST-based for Python; pattern-based for others.
    Only used when sandbox execution is not available for the detected language.
    """
    if language == "python":
        return _extract_ui_text_python_static(files)
    # Non-Python: pattern-based string extraction
    STRING_PATTERN = re.compile(r'"([^"\\]{5,})"')
    strings = set()
    for path in files:
        if path.suffix == ".py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in STRING_PATTERN.finditer(text):
            s = m.group(1)
            lower = s.lower()
            if any(kw in lower for kw in _CLI_KEYWORDS):
                normalized = _normalize_ui_line(s)
                if normalized:
                    strings.add(normalized)
    return strings


# ---------------------------------------------------------------------------
# Divergence calculation
# ---------------------------------------------------------------------------

def compute_divergence_pct(values: list) -> float:
    """
    Max percentage deviation from median.
    Returns 0.0 if median is 0.
    """
    if not values or all(v == 0 for v in values):
        return 0.0
    med = statistics.median(values)
    if med == 0:
        return 100.0 if any(v != 0 for v in values) else 0.0
    deviations = [abs(v - med) / med * 100 for v in values]
    return max(deviations)


def jaccard_similarity(set_a: set, set_b: set, set_c: set) -> float:
    """
    Pairwise Jaccard similarity across three sets, averaged.
    Jaccard(A,B) = |A∩B| / |A∪B|
    """
    pairs = [(set_a, set_b), (set_a, set_c), (set_b, set_c)]
    scores = []
    for x, y in pairs:
        union = x | y
        if not union:
            scores.append(1.0)
        else:
            scores.append(len(x & y) / len(union))
    return statistics.mean(scores) * 100  # return as percentage


def check_threshold(dimension: str, measured: float, thresholds: dict) -> tuple:
    """
    Returns (passed: bool, threshold: float).
    Similarity metrics are minimums; divergence metrics are maximums.
    """
    if dimension not in thresholds:
        return True, None  # No threshold configured = pass
    threshold = thresholds[dimension]
    if dimension in ("api_surface_similarity_pct", "ui_text_similarity_pct"):
        passed = measured >= threshold
    else:
        passed = measured <= threshold
    return passed, threshold


# ---------------------------------------------------------------------------
# Report building
# ---------------------------------------------------------------------------

def build_metrics_table(coder_metrics: dict, thresholds: dict) -> tuple:
    """Build the Markdown metrics table. Returns (table_md, results_dict)."""
    header = (
        "| Dimension | Coder-1 | Coder-2 | Coder-3 | "
        "Median | Divergence/Similarity | Threshold | Status |\n"
        "|-----------|---------|---------|---------|--------|----------------------|-----------|--------|\n"
    )

    dimensions = [
        ("loc_divergence_pct", "LOC", "loc"),
        ("class_count_divergence_pct", "Class Count", "class_count"),
        ("method_count_divergence_pct", "Method Count", "function_count"),
        ("cyclomatic_complexity_divergence_pct", "Mean Cyclomatic Complexity", "mean_complexity"),
        ("api_surface_similarity_pct", "API Surface Similarity %", "api_surface_similarity"),
        ("ui_text_similarity_pct", "UI Text Similarity %", "ui_text_similarity"),
    ]

    rows = []
    results = {}

    for dim_key, dim_label, metric_key in dimensions:
        if dim_key == "api_surface_similarity_pct":
            values = [0, 0, 0]
            measured = coder_metrics.get("_api_similarity", 0.0)
            med = 0
        elif dim_key == "ui_text_similarity_pct":
            values = [0, 0, 0]
            measured = coder_metrics.get("_ui_text_similarity", 0.0)
            med = 0
        else:
            values = [coder_metrics[c].get(metric_key, 0) for c in ["coder-1", "coder-2", "coder-3"]]
            measured = compute_divergence_pct(values)
            med = statistics.median(values) if values else 0

        passed, threshold = check_threshold(dim_key, measured, thresholds)
        status = "✅ PASS" if passed else "❌ FAIL"
        thresh_str = f"{threshold:.0f}" if threshold is not None else "N/A"

        if dim_key in ("api_surface_similarity_pct", "ui_text_similarity_pct"):
            v1 = v2 = v3 = "—"
            med_str = "—"
        else:
            v1, v2, v3 = [f"{v:.1f}" if isinstance(v, float) else str(v) for v in values]
            med_str = f"{med:.1f}" if isinstance(med, float) else str(int(med))

        meas_str = f"{measured:.1f}%"

        rows.append(
            f"| {dim_label} | {v1} | {v2} | {v3} | {med_str} | {meas_str} | {thresh_str}% | {status} |"
        )

        results[dim_key] = {
            "values": values,
            "median": med,
            "measured": measured,
            "threshold": threshold,
            "passed": passed,
        }

    return header + "\n".join(rows), results


def write_report(iteration: int, coder_metrics: dict, thresholds: dict, output_path: str) -> dict:
    """Write the metrics portion of the convergence report and return results dict."""
    table_md, results = build_metrics_table(coder_metrics, thresholds)

    structural_dims = ["loc_divergence_pct", "class_count_divergence_pct", "method_count_divergence_pct"]
    all_structural = all(results.get(d, {}).get("passed", True) for d in structural_dims)

    behavioral_pass = (
        results.get("cyclomatic_complexity_divergence_pct", {}).get("passed", True)
        or results.get("api_surface_similarity_pct", {}).get("passed", True)
    )

    interface_pass = results.get("ui_text_similarity_pct", {}).get("passed", True)

    overall_pass = all_structural and behavioral_pass and interface_pass

    failed_dims = [k for k, v in results.items() if not v.get("passed", True)]

    # Collect build/test/smoke results for the report
    build_res = coder_metrics.get("_build_results", {})
    test_res = coder_metrics.get("_test_results", {})
    smoke_res = coder_metrics.get("_smoke_results", {})
    compliant = coder_metrics.get("_compliant_coders", [])
    build_test_table_md = build_test_table(build_res, test_res, smoke_res) if build_res else "(not available)"
    compliance_summary = f"{len(compliant)}/3 coders — " + (
        "all pass" if len(compliant) == 3
        else ("none pass" if len(compliant) == 0
              else f"{', '.join(compliant)} pass; {', '.join(c for c in ['coder-1','coder-2','coder-3'] if c not in compliant)} non-compliant")
    )

    # Collect sandbox method info for the report
    sandbox_info = coder_metrics.get("_sandbox_methods", {})
    sandbox_lines = "\n".join(
        f"  - {cid}: {method}" for cid, method in sandbox_info.items()
    )

    report = f"""# Convergence Report — Iteration {iteration}
Generated: {datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")}

## Summary
- Overall convergence: {"PASS ✅" if overall_pass else "FAIL ❌"}
- Build/test compliance: {compliance_summary}
- Dimensions failed: {", ".join(failed_dims) if failed_dims else "None"}
- Dimensions passed: {", ".join(k for k in results if results[k].get("passed", True))}

## Build & Test Results

{build_test_table_md}

## UI Text Measurement Method
{sandbox_lines if sandbox_lines else "  (no sandbox info available)"}

## Metrics Table

{table_md}

<!-- Qualitative analysis added by Comparator Agent below this line -->
"""

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(report)

    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Spec-convergence code comparator")
    parser.add_argument("--impl-dir", required=True, help="Path to implementations/ directory")
    parser.add_argument("--config", required=True, help="Path to config/convergence.md")
    parser.add_argument("--output", required=True, help="Path to write the convergence report")
    parser.add_argument("--iteration", type=int, required=True, help="Current iteration number")
    args = parser.parse_args()

    impl_dir = Path(args.impl_dir)
    config = parse_config(args.config)

    coder_dirs = {
        "coder-1": impl_dir / "coder-1",
        "coder-2": impl_dir / "coder-2",
        "coder-3": impl_dir / "coder-3",
    }

    # Verify directories exist
    for cid, coder_dir in coder_dirs.items():
        if not coder_dir.exists():
            print(json.dumps({"error": f"{coder_dir} does not exist"}), file=sys.stderr)
            sys.exit(1)

    # --- Planning step: detect languages and check tool support ---
    lang_info = {}
    for cid, coder_dir in coder_dirs.items():
        lang = detect_language(coder_dir)
        invoke = get_invoke_command(coder_dir, lang)
        lang_info[cid] = {
            "language": lang,
            "sandbox_supported": invoke is not None,
            "invoke_cmd": invoke,
        }
    print(
        f"[comparator] Language detection: "
        + ", ".join(f"{cid}={info['language']} (sandbox={'yes' if info['sandbox_supported'] else 'no, fallback to static'})"
                    for cid, info in lang_info.items()),
        file=sys.stderr,
    )

    # --- Build, test, and smoke-test each coder ---
    build_results = {}
    test_results = {}
    smoke_results = {}

    for cid, coder_dir in coder_dirs.items():
        lang = lang_info[cid]["language"]
        print(f"[comparator] Building {cid} ({lang})...", file=sys.stderr)
        build_results[cid] = run_build(coder_dir, lang)
        if build_results[cid]["passed"]:
            print(f"[comparator] Running unit tests for {cid}...", file=sys.stderr)
            test_results[cid] = run_unit_tests(coder_dir, lang)
            # Smoke test using the binary produced by run_build
            binary_name = "expense-tracker-bin" + (".exe" if platform.system() == "Windows" else "")
            binary_path = coder_dir.resolve() / "build" / binary_name
            print(f"[comparator] Running smoke tests for {cid}...", file=sys.stderr)
            smoke_results[cid] = run_smoke_tests(binary_path)
        else:
            print(f"[comparator] Build FAILED for {cid} — skipping tests and smoke tests", file=sys.stderr)
            test_results[cid] = {"passed": False, "command": "skipped (build failed)", "output": "", "test_count": 0}
            smoke_results[cid] = {"passed": False, "results": [{"cmd": "skipped (build failed)", "exit_code": -1, "passed": False}]}

    compliant_coders = [cid for cid in coder_dirs if build_results[cid]["passed"] and test_results[cid]["passed"]]
    print(
        f"[comparator] Compliance: {len(compliant_coders)}/3 coders passed build+tests "
        f"({', '.join(compliant_coders) or 'none'})",
        file=sys.stderr,
    )

    if len(compliant_coders) == 0:
        print(json.dumps({"error": "All three coders failed to build or pass unit tests. Cannot measure convergence."}))
        sys.exit(1)

    # Collect metrics per coder
    coder_metrics = {}
    api_surfaces = {}
    ui_texts = {}
    sandbox_methods = {}

    for cid, coder_dir in coder_dirs.items():
        non_test_files = collect_non_test_files(coder_dir)
        all_files = collect_source_files(coder_dir)
        test_file_count = len(all_files) - len(non_test_files)

        loc = measure_loc(non_test_files)
        class_count = measure_class_count(non_test_files, coder_dir=coder_dir)
        function_metrics = measure_with_lizard(non_test_files, coder_dir=coder_dir)
        api_surface = extract_api_surface(non_test_files, coder_dir=coder_dir)

        # UI text: run the implementation in a sandbox and capture actual CLI output
        ui_text, method = capture_ui_text_from_sandbox(coder_dir)
        sandbox_methods[cid] = method

        api_surfaces[cid] = api_surface
        ui_texts[cid] = ui_text

        coder_metrics[cid] = {
            "loc": loc,
            "class_count": class_count,
            "function_count": function_metrics["function_count"],
            "mean_complexity": function_metrics["mean_complexity"],
            "api_surface": sorted(api_surface),
            "api_surface_size": len(api_surface),
            "ui_text_strings": sorted(ui_text),
            "ui_text_count": len(ui_text),
            "test_files_excluded": test_file_count,
            "language": lang_info[cid]["language"],
        }

    coder_metrics["_sandbox_methods"] = sandbox_methods

    # API surface similarity (cross-coder Jaccard)
    api_similarity = jaccard_similarity(
        api_surfaces["coder-1"],
        api_surfaces["coder-2"],
        api_surfaces["coder-3"],
    )
    coder_metrics["_api_similarity"] = api_similarity

    # UI text similarity (cross-coder Jaccard on sandbox-captured output)
    ui_text_similarity = jaccard_similarity(
        ui_texts["coder-1"],
        ui_texts["coder-2"],
        ui_texts["coder-3"],
    )
    coder_metrics["_ui_text_similarity"] = ui_text_similarity

    # Attach build/test results to coder_metrics so write_report can include them
    coder_metrics["_build_results"] = build_results
    coder_metrics["_test_results"] = test_results
    coder_metrics["_smoke_results"] = smoke_results
    coder_metrics["_compliant_coders"] = compliant_coders

    # Write report and get results
    results = write_report(args.iteration, coder_metrics, config, args.output)

    # Print structured JSON to stdout for agent consumption
    output = {
        "iteration": args.iteration,
        "language_info": lang_info,
        "build_results": {
            cid: {"passed": r["passed"], "command": r["command"], "output": r["output"][:500]}
            for cid, r in build_results.items()
        },
        "test_results": {
            cid: {"passed": r["passed"], "command": r["command"], "test_count": r["test_count"],
                  "output": r["output"][:1000]}
            for cid, r in test_results.items()
        },
        "smoke_results": {
            cid: {"passed": r["passed"],
                  "results": [{"cmd": s["cmd"], "exit_code": s["exit_code"], "passed": s["passed"]}
                               for s in r["results"]]}
            for cid, r in smoke_results.items()
        },
        "compliant_coders": compliant_coders,
        "metrics": {k: v for k, v in coder_metrics.items() if not k.startswith("_")},
        "api_surface_similarity": api_similarity,
        "ui_text_similarity": ui_text_similarity,
        "ui_text_method": sandbox_methods,
        "thresholds": config,
        "results": {
            k: {
                "measured": v["measured"],
                "threshold": v["threshold"],
                "passed": v["passed"],
            }
            for k, v in results.items()
        },
        "overall_pass": all(v["passed"] for v in results.values()),
        "failed_dimensions": [k for k, v in results.items() if not v["passed"]],
        "report_path": args.output,
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
