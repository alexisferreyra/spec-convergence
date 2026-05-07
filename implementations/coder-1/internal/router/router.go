// Package router dispatches parsed commands to the appropriate handlers.
package router

import (
	"fmt"
	"io"

	"expense-tracker/internal/formatter"
	"expense-tracker/internal/handlers"
	"expense-tracker/internal/models"
	"expense-tracker/internal/storage"
)

const helpText = `Usage: expense-tracker <command> [arguments]

Commands:
  add <description> <amount>   Add a new expense
  list                         List all expenses
  remove <id>                  Remove an expense by ID
  summary                      Show monthly expense summary
  help                         Show this help message`

// Route dispatches the parsed command to the appropriate handler.
// All output, including errors, is written to w.
func Route(cmd models.ParsedCommand, store *storage.Storage, w io.Writer) error {
	switch cmd.CommandName {
	case "add":
		args := cmd.Arguments.(models.AddArguments)
		return handlers.AddExpense(w, args.Description, args.Amount, store)

	case "remove":
		args := cmd.Arguments.(models.RemoveArguments)
		err := handlers.RemoveExpense(w, args.ExpenseID, store)
		if err != nil {
			appErr, ok := err.(*models.AppError)
			if ok {
				fmt.Fprintln(w, formatter.FormatError(appErr.Message))
				return appErr
			}
			return err
		}
		return nil

	case "list":
		return handlers.ListExpenses(w, store)

	case "summary":
		return handlers.SummarizeExpenses(w, store)

	case "help":
		fmt.Fprintln(w, helpText)
		return nil

	default:
		errMsg := fmt.Sprintf("unknown command '%s'. Run 'expense-tracker help' for usage.", cmd.CommandName)
		fmt.Fprintln(w, formatter.FormatError(errMsg))
		return &models.AppError{Code: 1, Message: errMsg}
	}
}
