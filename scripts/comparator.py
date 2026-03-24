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
import json
import re
import statistics
import sys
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


def collect_source_files(coder_dir: Path) -> list:
    """Return all non-binary, non-hidden source files under coder_dir."""
    files = []
    for path in coder_dir.rglob("*"):
        if path.is_file():
            # Skip hidden files and files in ignored dirs
            parts = path.parts
            if any(part.startswith(".") or part in IGNORED_DIRS for part in parts):
                continue
            if path.suffix.lower() in BINARY_EXTENSIONS:
                continue
            files.append(path)
    return files


# ---------------------------------------------------------------------------
# LOC measurement
# ---------------------------------------------------------------------------

def is_comment_line(line: str, in_block_comment: bool) -> tuple:
    """
    Heuristic: detect comment lines across common languages.
    Returns (is_comment, updated_in_block_comment).
    """
    stripped = line.strip()

    # Block comment transitions (C-style)
    if in_block_comment:
        if "*/" in stripped:
            return True, False
        return True, True
    if stripped.startswith("/*"):
        if "*/" in stripped[2:]:
            return True, False
        return True, True

    # Single-line comment styles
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
# Folder structure metrics
# ---------------------------------------------------------------------------

def measure_folder_metrics(coder_dir: Path, files: list) -> dict:
    """
    Returns:
        folder_count: number of unique directories containing source files
        max_depth: maximum nesting depth relative to coder_dir
        folder_names: set of directory name strings (not full paths)
    """
    dirs = set()
    for f in files:
        dirs.add(f.parent)

    if not dirs:
        return {"folder_count": 0, "max_depth": 0, "folder_names": set()}

    max_depth = 0
    folder_names = set()
    for d in dirs:
        try:
            rel = d.relative_to(coder_dir)
            depth = len(rel.parts)
            max_depth = max(max_depth, depth)
            for part in rel.parts:
                folder_names.add(part)
        except ValueError:
            pass

    return {
        "folder_count": len(dirs),
        "max_depth": max_depth,
        "folder_names": folder_names,
    }


# ---------------------------------------------------------------------------
# Class/module count (heuristic, language-agnostic)
# ---------------------------------------------------------------------------

CLASS_PATTERNS = re.compile(
    r"^\s*(class|struct|interface|type|object|record|enum|trait|protocol)\s+\w+",
    re.MULTILINE,
)


def measure_class_count(files: list) -> int:
    """Heuristic count of class/struct/interface definitions."""
    total = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        total += len(CLASS_PATTERNS.findall(text))
    return total


# ---------------------------------------------------------------------------
# Function/method count and cyclomatic complexity via lizard
# ---------------------------------------------------------------------------

def measure_with_lizard(files: list) -> dict:
    """
    Use lizard for function-level metrics if available.
    Falls back to regex-based counting if lizard is not installed.
    Returns: { functions: [{ name, complexity, loc }], mean_complexity, function_count }
    """
    try:
        import lizard  # type: ignore
    except ImportError:
        return _measure_functions_fallback(files)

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


FUNCTION_PATTERN = re.compile(
    r"^\s*(def |func |function |fn |sub |void |public |private |protected |static )"
    r"[\w<>\[\]]+\s*\(",
    re.MULTILINE,
)


def _measure_functions_fallback(files: list) -> dict:
    """Regex-based function counting fallback when lizard is unavailable."""
    count = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        count += len(FUNCTION_PATTERN.findall(text))
    return {
        "functions": [],
        "mean_complexity": 0.0,
        "function_count": count,
        "note": "lizard not available; complexity measurement unavailable",
    }


# ---------------------------------------------------------------------------
# API surface extraction
# ---------------------------------------------------------------------------

PUBLIC_FUNCTION_PATTERNS = [
    # Python: def name(...), not starting with _
    re.compile(r"^def\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(", re.MULTILINE),
    # Go/Rust: fn Name or func Name (capital first letter = public in Go)
    re.compile(r"^(?:pub\s+)?(?:func|fn)\s+([A-Z][a-zA-Z0-9_]*)\s*[\(<]", re.MULTILINE),
    # Java/C#: public Type methodName(
    re.compile(r"public\s+\w[\w<>\[\]]*\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(", re.MULTILINE),
    # TypeScript/JavaScript: export function name or export const name =
    re.compile(r"export\s+(?:function|const|async function)\s+([a-zA-Z][a-zA-Z0-9_]*)", re.MULTILINE),
]


def extract_api_surface(files: list) -> set:
    """Heuristic extraction of public function/method names."""
    names = set()
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for pattern in PUBLIC_FUNCTION_PATTERNS:
            for match in pattern.finditer(text):
                name = match.group(1)
                # Skip names that look like private conventions
                if not name.startswith("_"):
                    names.add(name)
    return names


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
    api_surface is a minimum; all others are maximums.
    """
    if dimension not in thresholds:
        return True, None  # No threshold configured = pass
    threshold = thresholds[dimension]
    if dimension == "api_surface_similarity_pct":
        passed = measured >= threshold
    else:
        passed = measured <= threshold
    return passed, threshold


# ---------------------------------------------------------------------------
# Report building
# ---------------------------------------------------------------------------

def build_metrics_table(coder_metrics: dict, thresholds: dict) -> str:
    """Build the Markdown metrics table."""
    header = (
        "| Dimension | Coder-1 | Coder-2 | Coder-3 | "
        "Median | Divergence/Similarity | Threshold | Status |\n"
        "|-----------|---------|---------|---------|--------|----------------------|-----------|--------|\n"
    )

    dimensions = [
        ("loc_divergence_pct", "LOC", "loc"),
        ("file_count_divergence_pct", "File Count", "file_count"),
        ("class_count_divergence_pct", "Class Count", "class_count"),
        ("method_count_divergence_pct", "Method Count", "function_count"),
        ("folder_depth_divergence_pct", "Folder Depth", "max_depth"),
        ("cyclomatic_complexity_divergence_pct", "Mean Cyclomatic Complexity", "mean_complexity"),
        ("api_surface_similarity_pct", "API Surface Similarity %", "api_surface_similarity"),
    ]

    rows = []
    results = {}

    for dim_key, dim_label, metric_key in dimensions:
        values = [coder_metrics[c].get(metric_key, 0) for c in ["coder-1", "coder-2", "coder-3"]]

        if dim_key == "api_surface_similarity_pct":
            measured = coder_metrics.get("_api_similarity", 0.0)
        else:
            measured = compute_divergence_pct(values)

        med = statistics.median(values) if values else 0
        passed, threshold = check_threshold(dim_key, measured, thresholds)
        status = "✅ PASS" if passed else "❌ FAIL"
        thresh_str = f"{threshold:.0f}" if threshold is not None else "N/A"

        # Format values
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

    all_structural = all(
        results.get(d, {}).get("passed", True)
        for d in [
            "loc_divergence_pct", "file_count_divergence_pct",
            "class_count_divergence_pct", "method_count_divergence_pct",
            "folder_depth_divergence_pct",
        ]
    )
    behavioral_pass = (
        results.get("cyclomatic_complexity_divergence_pct", {}).get("passed", True)
        or results.get("api_surface_similarity_pct", {}).get("passed", True)
    )
    overall_pass = all_structural and behavioral_pass

    failed_dims = [k for k, v in results.items() if not v.get("passed", True)]

    report = f"""# Convergence Report — Iteration {iteration}
Generated: {datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")}

## Summary
- Overall convergence: {"PASS ✅" if overall_pass else "FAIL ❌"}
- Dimensions failed: {", ".join(failed_dims) if failed_dims else "None"}
- Dimensions passed: {", ".join(k for k in results if results[k].get("passed", True))}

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
    for cid, cdir in coder_dirs.items():
        if not cdir.exists():
            print(json.dumps({"error": f"{cdir} does not exist"}), file=sys.stderr)
            sys.exit(1)

    # Collect metrics per coder
    coder_metrics = {}
    api_surfaces = {}

    for cid, cdir in coder_dirs.items():
        files = collect_source_files(cdir)
        loc = measure_loc(files)
        folder_metrics = measure_folder_metrics(cdir, files)
        class_count = measure_class_count(files)
        function_metrics = measure_with_lizard(files)
        api_surface = extract_api_surface(files)

        api_surfaces[cid] = api_surface
        coder_metrics[cid] = {
            "loc": loc,
            "file_count": len(files),
            "class_count": class_count,
            "function_count": function_metrics["function_count"],
            "mean_complexity": function_metrics["mean_complexity"],
            "max_depth": folder_metrics["max_depth"],
            "folder_count": folder_metrics["folder_count"],
            "folder_names": list(folder_metrics.get("folder_names", set())),
            "api_surface": list(api_surface),
            "api_surface_size": len(api_surface),
        }

    # API surface similarity
    api_similarity = jaccard_similarity(
        api_surfaces["coder-1"],
        api_surfaces["coder-2"],
        api_surfaces["coder-3"],
    )
    coder_metrics["_api_similarity"] = api_similarity

    # Write report and get results
    results = write_report(args.iteration, coder_metrics, config, args.output)

    # Print structured JSON to stdout for agent consumption
    output = {
        "iteration": args.iteration,
        "metrics": {k: v for k, v in coder_metrics.items() if not k.startswith("_")},
        "api_surface_similarity": api_similarity,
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
