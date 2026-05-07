// Package router dispatches parsed commands to their respective handlers.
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

// Route dispatches a parsed command to the appropriate handler.
// All output is written to w.
func Route(cmd models.ParsedCommand, store *storage.Storage, w io.Writer) error {
	switch cmd.CommandName {
	case "add":
		args := cmd.Arguments.(models.AddArguments)
		return handlers.AddExpense(w, args.Description, args.Amount, store)

	case "remove":
		args := cmd.Arguments.(models.RemoveArguments)
		return handlers.RemoveExpense(w, args.ExpenseID, store)

	case "list":
		return handlers.ListExpenses(w, store)

	case "summary":
		return handlers.SummarizeExpenses(w, store)

	case "help":
		fmt.Fprintln(w, helpText)
		return nil

	default:
		return &models.AppError{
			Code:    1,
			Message: formatter.FormatError(fmt.Sprintf("unknown command '%s'. Run 'expense-tracker help' for usage.", cmd.CommandName)),
		}
	}
}
