// Command expense-tracker is the entry point for the expense tracking CLI application.
package main

import (
	"fmt"
	"io"
	"os"

	"expense-tracker/internal/formatter"
	"expense-tracker/internal/models"
	"expense-tracker/internal/parser"
	"expense-tracker/internal/router"
	"expense-tracker/internal/storage"
)

func main() {
	os.Exit(run(os.Args[1:], os.Stdout))
}

// run is the testable core of main. It returns the process exit code.
func run(args []string, w io.Writer) int {
	store := storage.NewStorage()

	cmd, err := parser.ParseArgv(args)
	if err != nil {
		appErr, ok := err.(*models.AppError)
		if ok {
			// Usage hints (missing args) must NOT be prefixed with "Error: "
			if isUsageHint(appErr.Message) {
				fmt.Fprintln(os.Stderr, appErr.Message)
			} else {
				fmt.Fprintln(os.Stderr, formatter.FormatError(appErr.Message))
			}
			return appErr.Code
		}
		fmt.Fprintln(os.Stderr, formatter.FormatError(err.Error()))
		return 1
	}

	if err := router.Route(cmd, store, w); err != nil {
		appErr, ok := err.(*models.AppError)
		if ok {
			return appErr.Code
		}
		return 1
	}

	return 0
}

// isUsageHint returns true if the message is a bare usage hint (starts with "Usage:").
// Usage hints must not be prefixed with "Error: ".
func isUsageHint(msg string) bool {
	return len(msg) >= 6 && msg[:6] == "Usage:"
}
