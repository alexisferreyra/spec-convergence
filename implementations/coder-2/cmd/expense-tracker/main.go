package main

import (
	"expense-tracker/internal/formatter"
	"expense-tracker/internal/models"
	"expense-tracker/internal/parser"
	"expense-tracker/internal/router"
	"expense-tracker/internal/storage"
	"fmt"
	"os"
)

func main() {
	args := os.Args[1:]

	cmd, err := parser.ParseArgv(args)
	if err != nil {
		// Check for usage hint (sentinel) errors — written verbatim to stderr
		if hint, ok := parser.GetUsageHint(err); ok {
			fmt.Fprintln(os.Stderr, hint)
			os.Exit(1)
		}
		// Regular app error — write formatted error to stderr
		if appErr, ok := err.(*models.AppError); ok {
			fmt.Fprintln(os.Stderr, formatter.FormatError(appErr.Message))
			os.Exit(appErr.Code)
		}
		fmt.Fprintln(os.Stderr, formatter.FormatError(err.Error()))
		os.Exit(1)
	}

	store := storage.NewStorage()
	// Route writes all output (including error messages) to os.Stdout.
	// If it returns an error, the error message was already written to w;
	// we only need to exit with the appropriate code.
	if err := router.Route(cmd, store, os.Stdout); err != nil {
		if appErr, ok := err.(*models.AppError); ok {
			os.Exit(appErr.Code)
		}
		os.Exit(1)
	}
}
