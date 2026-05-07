// Package parser implements CLI argument parsing for the expense tracker.
package parser

import (
	"fmt"
	"strconv"
	"strings"

	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
)

// ParseArgv parses the command-line arguments (excluding the program name) and returns
// a ParsedCommand. It returns an error for unknown commands or invalid arguments.
func ParseArgv(args []string) (models.ParsedCommand, error) {
	if len(args) == 0 {
		return models.ParsedCommand{
			CommandName: "help",
			Arguments:   models.HelpArguments{},
		}, nil
	}

	cmd := args[0]
	rest := args[1:]

	switch cmd {
	case "add":
		return parseAdd(rest)
	case "remove":
		return parseRemove(rest)
	case "list":
		return models.ParsedCommand{CommandName: "list", Arguments: models.ListArguments{}}, nil
	case "summary":
		return models.ParsedCommand{CommandName: "summary", Arguments: models.SummaryArguments{}}, nil
	case "help":
		return models.ParsedCommand{CommandName: "help", Arguments: models.HelpArguments{}}, nil
	default:
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("unknown command '%s'. Run 'expense-tracker help' for usage.", cmd),
		}
	}
}

// parseAdd parses arguments for the add command.
func parseAdd(args []string) (models.ParsedCommand, error) {
	if len(args) < 2 {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "Usage: expense-tracker add <description> <amount>",
		}
	}

	description := strings.TrimSpace(args[0])
	rawAmount := strings.TrimSpace(args[1])

	if rawAmount == "" {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "amount must be a number (e.g., 9.99 or 10).",
		}
	}

	cents, err := algorithms.ParseAmount(rawAmount)
	if err != nil {
		return models.ParsedCommand{}, err
	}

	if description == "" {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "description must not be empty.",
		}
	}

	return models.ParsedCommand{
		CommandName: "add",
		Arguments: models.AddArguments{
			Description: description,
			Amount:      cents,
		},
	}, nil
}

// parseRemove parses arguments for the remove command.
func parseRemove(args []string) (models.ParsedCommand, error) {
	if len(args) < 1 {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "Usage: expense-tracker remove <id>",
		}
	}

	idStr := strings.TrimSpace(args[0])
	id, err := strconv.ParseInt(idStr, 10, 64)
	if err != nil || id <= 0 {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "ID must be a positive integer.",
		}
	}

	return models.ParsedCommand{
		CommandName: "remove",
		Arguments:   models.RemoveArguments{ExpenseID: id},
	}, nil
}
