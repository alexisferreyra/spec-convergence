// Command expense-tracker is a CLI tool for tracking personal expenses.
package main

import (
	"fmt"
	"os"

	"expense-tracker/internal/formatter"
	"expense-tracker/internal/models"
	"expense-tracker/internal/parser"
	"expense-tracker/internal/router"
	"expense-tracker/internal/storage"
)

func main() {
	args := os.Args[1:]

	cmd, err := parser.ParseArgv(args)
	if err != nil {
		if appErr, ok := err.(*models.AppError); ok {
			// If Message is empty, usage was already written to stderr by parser
			if appErr.Message != "" {
				fmt.Fprintln(os.Stderr, formatter.FormatError(appErr.Message))
			}
			os.Exit(appErr.Code)
		}
		fmt.Fprintln(os.Stderr, formatter.FormatError(err.Error()))
		os.Exit(1)
	}

	store := storage.NewStorage()

	if err := router.Route(cmd, store, os.Stdout); err != nil {
		if appErr, ok := err.(*models.AppError); ok {
			fmt.Fprintln(os.Stderr, formatter.FormatError(appErr.Message))
			os.Exit(appErr.Code)
		}
		fmt.Fprintln(os.Stderr, formatter.FormatError(err.Error()))
		os.Exit(1)
	}
}
