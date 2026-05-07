# Convergence Configuration

This file is parsed by the Feedback Loop Agent and the comparator script.
Each threshold uses the `Value:` line format — do not change the key names or format.

---

## Pipeline Settings

### max_iterations
Value: 10
Description: Maximum feedback loop iterations before halting and reporting the best result achieved.

### parallel_coders
Value: 3
Description: Number of independent coding agents to run per iteration.

---

## Structural Thresholds

Divergence is measured as the maximum percentage deviation from the median across all coders.
Formula: `max(|vi - median| / median * 100)` for each coder value `vi`.

### loc_divergence_pct
Value: 15
Description: Max allowed % divergence in total lines of code (non-blank, non-comment). High divergence here suggests scope ambiguity in the high-level spec.

### class_count_divergence_pct
Value: 20
Description: Max allowed % divergence in number of classes or equivalent modules. Maps to component definition ambiguity in the tech spec.

### method_count_divergence_pct
Value: 20
Description: Max allowed % divergence in total number of methods or functions. Maps to interface/API surface ambiguity.

---

## Behavioral Thresholds

### cyclomatic_complexity_divergence_pct
Value: 20
Description: Max allowed % divergence in mean cyclomatic complexity per function across implementations. High divergence indicates algorithmic ambiguity in the tech spec — pseudocode needs more detail.

### api_surface_similarity_pct
Value: 90
Description: Minimum % Jaccard similarity required in public API surface (function/method/class names). Measured using AST for Python (deterministic, follows public/private convention) and visibility keywords for typed languages. Below this threshold means coders are building fundamentally different interfaces — a strong signal for tech spec disambiguation.

---

## Interface Thresholds

### ui_text_similarity_pct
Value: 100
Description: Minimum % Jaccard similarity required in user-facing UI text strings (CLI command names, error messages, success messages, usage hints). Measured by extracting string literals from source code using AST (Python) or regex (other languages), filtering for CLI-facing patterns, then comparing normalized strings across coders. For text-based CLI apps this measures whether coders implemented the same user-visible interface contract. For components with actual UI, this measures layout and content similarity.

---

## Acceptance Criteria

For the pipeline to accept a result, ALL of the following must hold:
- All structural thresholds pass (loc, class_count, method_count)
- At least ONE behavioral threshold passes (cyclomatic_complexity OR api_surface_similarity)
- The interface threshold passes (ui_text_similarity)

Note: `api_surface_similarity_pct` and `ui_text_similarity_pct` are minimums (higher is better), while all `_divergence_pct` values are maximums (lower is better).

---

## Re-entry Decision Rules

The Feedback Loop Agent uses these rules to decide which pipeline stage to re-enter:

| Failed Dimensions                                    | Re-entry Stage    |
|------------------------------------------------------|-------------------|
| loc_divergence_pct                                   | high_level_spec   |
| class_count_divergence_pct, method_count_divergence  | tech_spec         |
| cyclomatic_complexity_divergence_pct only            | tech_spec         |
| api_surface_similarity_pct only                      | tech_spec         |
| ui_text_similarity_pct only                          | tech_spec         |
| Multiple structural + behavioral/interface failures  | high_level_spec   |

When in doubt about re-entry stage, default to `high_level_spec`.
