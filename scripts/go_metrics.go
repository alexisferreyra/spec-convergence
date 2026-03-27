//go:build ignore

// go_metrics.go — Go AST analyzer for the spec-convergence comparator.
//
// Usage:
//   go run scripts/go_metrics.go <dir>
//
// Output: JSON to stdout with the following fields:
//   struct_count     int     — number of struct type declarations (non-test files)
//   function_count   int     — number of function declarations (non-test files)
//   exported_names   []str   — sorted list of all exported identifiers (funcs + types)
//   mean_complexity  float64 — mean cyclomatic complexity across all functions
//   file_count       int     — number of non-test .go files analyzed
//   error            string  — set only on fatal error
//
// Invoked by comparator.py when a Go implementation is detected.
// The //go:build ignore tag prevents this file from being compiled as part of
// any Go module it happens to live near.

package main

import (
	"encoding/json"
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"math"
	"os"
	"path/filepath"
	"strings"
)

// Metrics holds all computed values for one coder directory.
type Metrics struct {
	StructCount    int      `json:"struct_count"`
	FunctionCount  int      `json:"function_count"`
	ExportedNames  []string `json:"exported_names"`
	MeanComplexity float64  `json:"mean_complexity"`
	FileCount      int      `json:"file_count"`
	Error          string   `json:"error,omitempty"`
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintf(os.Stderr, "usage: go run go_metrics.go <dir>\n")
		os.Exit(1)
	}
	dir := os.Args[1]

	m, err := analyzeDir(dir)
	if err != nil {
		m = Metrics{Error: err.Error()}
	}

	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(m); err != nil {
		fmt.Fprintf(os.Stderr, "json encode error: %v\n", err)
		os.Exit(1)
	}
}

// analyzeDir walks dir, parses all non-test .go files, and returns metrics.
func analyzeDir(dir string) (Metrics, error) {
	var m Metrics
	var complexities []int
	exportedSet := map[string]bool{}

	err := filepath.WalkDir(dir, func(path string, d os.DirEntry, walkErr error) error {
		if walkErr != nil {
			return nil // skip unreadable entries
		}
		if d.IsDir() {
			name := d.Name()
			if strings.HasPrefix(name, ".") || name == "vendor" || name == "testdata" {
				return filepath.SkipDir
			}
			return nil
		}

		// Only process .go files; skip test files.
		if !strings.HasSuffix(path, ".go") {
			return nil
		}
		if strings.HasSuffix(path, "_test.go") {
			return nil
		}

		m.FileCount++
		fset := token.NewFileSet()
		f, parseErr := parser.ParseFile(fset, path, nil, 0)
		if parseErr != nil {
			return nil // skip unparseable files; don't abort
		}

		ast.Inspect(f, func(n ast.Node) bool {
			switch node := n.(type) {

			case *ast.GenDecl:
				// Count struct and interface type declarations.
				for _, spec := range node.Specs {
					ts, ok := spec.(*ast.TypeSpec)
					if !ok {
						continue
					}
					switch ts.Type.(type) {
					case *ast.StructType:
						m.StructCount++
					case *ast.InterfaceType:
						// interfaces count toward "class-like" definitions
						m.StructCount++
					}
					if ast.IsExported(ts.Name.Name) {
						exportedSet[ts.Name.Name] = true
					}
				}

			case *ast.FuncDecl:
				m.FunctionCount++
				if ast.IsExported(node.Name.Name) {
					exportedSet[node.Name.Name] = true
				}
				// Cyclomatic complexity = 1 + decision points in body
				complexity := 1 + countBranches(node.Body)
				complexities = append(complexities, complexity)
			}
			return true
		})
		return nil
	})
	if err != nil {
		return m, err
	}

	// Mean complexity
	if len(complexities) > 0 {
		total := 0
		for _, c := range complexities {
			total += c
		}
		raw := float64(total) / float64(len(complexities))
		m.MeanComplexity = math.Round(raw*100) / 100
	}

	// Sorted exported names
	names := make([]string, 0, len(exportedSet))
	for name := range exportedSet {
		names = append(names, name)
	}
	sortStrings(names)
	m.ExportedNames = names

	return m, nil
}

// countBranches counts decision points in a function body for cyclomatic complexity.
// Counts: if, for/range, switch case clauses, select comm clauses, && and || operators.
func countBranches(body *ast.BlockStmt) int {
	if body == nil {
		return 0
	}
	count := 0
	ast.Inspect(body, func(n ast.Node) bool {
		switch node := n.(type) {
		case *ast.IfStmt:
			count++
		case *ast.ForStmt:
			count++
		case *ast.RangeStmt:
			count++
		case *ast.CaseClause:
			// Each non-default case in a switch
			if node.List != nil {
				count++
			}
		case *ast.CommClause:
			// Each non-default case in a select
			if node.Comm != nil {
				count++
			}
		case *ast.BinaryExpr:
			switch node.Op.String() {
			case "&&", "||":
				count++
			}
		}
		return true
	})
	return count
}

// sortStrings performs an in-place ascending sort using insertion sort.
// Avoids importing "sort" to keep this file self-contained.
func sortStrings(s []string) {
	for i := 1; i < len(s); i++ {
		key := s[i]
		j := i - 1
		for j >= 0 && s[j] > key {
			s[j+1] = s[j]
			j--
		}
		s[j+1] = key
	}
}
