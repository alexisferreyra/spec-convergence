// Package parser handles parsing of CLI arguments into ParsedCommand structures.
package parser

import (
	"fmt"
	"os"
	"strconv"
	"strings"

	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
)

// ParseArgv parses the command-line arguments (excluding program name) into a ParsedCommand.
// For commands with missing required arguments, an error is returned and the usage message
// is written to stderr directly.
func ParseArgv(args []string) (models.ParsedCommand, error) {
	if len(args) == 0 {
		return models.ParsedCommand{
			CommandName: "help",
			Arguments:   models.HelpArguments{},
		}, nil
	}

	cmd := args[0]

	switch cmd {
	case "add":
		return parseAdd(args[1:])
	case "remove":
		return parseRemove(args[1:])
	case "list":
		return models.ParsedCommand{
			CommandName: "list",
			Arguments:   models.ListArguments{},
		}, nil
	case "summary":
		return models.ParsedCommand{
			CommandName: "summary",
			Arguments:   models.SummaryArguments{},
		}, nil
	case "help":
		return models.ParsedCommand{
			CommandName: "help",
			Arguments:   models.HelpArguments{},
		}, nil
	default:
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("unknown command '%s'. Run 'expense-tracker help' for usage.", cmd),
		}
	}
}

func parseAdd(args []string) (models.ParsedCommand, error) {
	if len(args) < 2 {
		fmt.Fprintln(os.Stderr, "Usage: expense-tracker add <description> <amount>")
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "",
		}
	}

	description := args[0]
	rawAmount := args[1]

	// Check for whitespace-only amount before checking empty description
	if strings.TrimSpace(rawAmount) == "" {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "amount must be a number (e.g., 9.99 or 10).",
		}
	}

	if strings.TrimSpace(description) == "" {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "description must not be empty.",
		}
	}

	cents, err := algorithms.ParseAmount(rawAmount)
	if err != nil {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: err.Error(),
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

func parseRemove(args []string) (models.ParsedCommand, error) {
	if len(args) < 1 {
		fmt.Fprintln(os.Stderr, "Usage: expense-tracker remove <id>")
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "",
		}
	}

	idStr := args[0]
	id, err := strconv.ParseInt(idStr, 10, 64)
	if err != nil || id <= 0 {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "ID must be a positive integer.",
		}
	}

	return models.ParsedCommand{
		CommandName: "remove",
		Arguments: models.RemoveArguments{
			ExpenseID: id,
		},
	}, nil
}
