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
    # Python: check for canonical entry point first
    if (coder_dir / "expense_tracker.py").exists():
        return "python"
    py_count = sum(1 for _ in coder_dir.rglob("*.py"))
    if py_count > 0:
        return "python"
    # Go: check for .go files
    go_count = sum(1 for _ in coder_dir.rglob("*.go"))
    if go_count > 0:
        return "go"  # not yet fully supported; sandbox will fall back to static
    # Rust
    rs_count = sum(1 for _ in coder_dir.rglob("*.rs"))
    if rs_count > 0:
        return "rust"  # not yet fully supported
    return "unknown"


def get_invoke_command(coder_dir: Path, language: str) -> list | None:
    """
    Return the subprocess command list to invoke the CLI entry point.
    Returns None if the language is not yet supported for sandbox execution.
    Add new language support here incrementally as needed.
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
    # Other languages (go, rust, etc.) not yet supported for sandbox execution.
    # Add support here when implementations in those languages appear.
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

IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache"}

# Directories that contain test files — excluded from structural/behavioral metrics
TEST_DIRS = {"tests", "test", "spec", "specs", "__tests__"}


def is_test_file(path: Path) -> bool:
    """
    Return True if the file is a test file that should be excluded from
    structural/behavioral metrics (LOC, class count, method count,
    cyclomatic complexity, API surface, UI text).

    A file is a test file if:
    - It lives inside a directory named in TEST_DIRS (at any depth), OR
    - Its filename matches test_*.py, *_test.py, *_spec.py, spec_*.py
    """
    parts = path.parts
    for part in parts[:-1]:  # directory components only
        if part.lower() in TEST_DIRS:
            return True
    name = path.name.lower()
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


def measure_class_count(files: list) -> int:
    """
    Count class/struct/type definitions.
    Uses Python AST for Python files (accurate, no false positives from strings/comments).
    Uses conservative pattern matching for non-Python languages until AST support is added.
    """
    py_files = [f for f in files if f.suffix == ".py"]
    if py_files:
        return _measure_class_count_python(files)
    # Non-Python: conservative pattern fallback
    # TODO: add language-specific AST support incrementally (e.g., go/ast for Go)
    total = 0
    for path in [f for f in files if f.suffix != ".py"]:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        total += len(_CLASS_PATTERN_NOPYTHON.findall(text))
    return total


# ---------------------------------------------------------------------------
# Function/method count and cyclomatic complexity via lizard
# ---------------------------------------------------------------------------

def measure_with_lizard(files: list) -> dict:
    """
    Use lizard for function-level metrics if available.
    Falls back to AST-based counting for Python if lizard is not installed.
    Returns: { functions: [{ name, complexity, loc }], mean_complexity, function_count }
    """
    try:
        import lizard  # type: ignore
    except ImportError:
        return _measure_functions_ast_fallback(files)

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


def _measure_functions_ast_fallback(files: list) -> dict:
    """
    AST-based function counting for Python when lizard is unavailable.
    Counts all FunctionDef and AsyncFunctionDef nodes.
    """
    py_files = [f for f in files if f.suffix == ".py"]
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

    non_py = [f for f in files if f.suffix != ".py"]
    # For non-Python without lizard, count is unavailable
    note = "lizard not available; complexity unavailable"
    if non_py and not py_files:
        note += "; non-Python AST fallback not implemented"

    return {
        "functions": [],
        "mean_complexity": 0.0,
        "function_count": count,
        "note": note,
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


def extract_api_surface(files: list) -> set:
    """
    Extract public API surface using language-appropriate deterministic method.
    AST-based for Python; pattern-based for others until language-specific AST is added.
    """
    py_files = [f for f in files if f.suffix == ".py"]
    if py_files:
        return _extract_api_surface_python(files)
    else:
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
    """
    language = detect_language(coder_dir)
    invoke_cmd = get_invoke_command(coder_dir, language)

    if invoke_cmd is None:
        # Language not yet supported for sandbox execution — fall back to static analysis
        non_test_files = collect_non_test_files(coder_dir)
        strings = _extract_ui_text_static(non_test_files, language)
        return strings, f"static_fallback ({language})"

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

    # Collect sandbox method info for the report
    sandbox_info = coder_metrics.get("_sandbox_methods", {})
    sandbox_lines = "\n".join(
        f"  - {cid}: {method}" for cid, method in sandbox_info.items()
    )

    report = f"""# Convergence Report — Iteration {iteration}
Generated: {datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")}

## Summary
- Overall convergence: {"PASS ✅" if overall_pass else "FAIL ❌"}
- Dimensions failed: {", ".join(failed_dims) if failed_dims else "None"}
- Dimensions passed: {", ".join(k for k in results if results[k].get("passed", True))}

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
        class_count = measure_class_count(non_test_files)
        function_metrics = measure_with_lizard(non_test_files)
        api_surface = extract_api_surface(non_test_files)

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

    # Write report and get results
    results = write_report(args.iteration, coder_metrics, config, args.output)

    # Print structured JSON to stdout for agent consumption
    output = {
        "iteration": args.iteration,
        "language_info": lang_info,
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
