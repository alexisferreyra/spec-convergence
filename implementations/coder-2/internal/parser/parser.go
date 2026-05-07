package parser

import (
	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
	"fmt"
	"strconv"
	"strings"
)

// ParseArgv parses CLI arguments into a ParsedCommand.
// Returns an error for unknown commands or usage-hint sentinel errors.
func ParseArgv(args []string) (models.ParsedCommand, error) {
	if len(args) == 0 {
		return models.ParsedCommand{CommandName: "help", Arguments: models.HelpArguments{}}, nil
	}

	cmd := args[0]
	rest := args[1:]

	switch cmd {
	case "add":
		return parseAdd(rest)
	case "list":
		return models.ParsedCommand{CommandName: "list", Arguments: models.ListArguments{}}, nil
	case "remove":
		return parseRemove(rest)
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

func parseAdd(args []string) (models.ParsedCommand, error) {
	if len(args) < 2 {
		return models.ParsedCommand{}, &usageError{hint: "Usage: expense-tracker add <description> <amount>"}
	}

	description := strings.TrimSpace(args[0])
	rawAmount := args[1]

	if description == "" {
		return models.ParsedCommand{}, &models.AppError{
			Code:    1,
			Message: "description must not be empty.",
		}
	}

	amount, err := algorithms.ParseAmount(rawAmount)
	if err != nil {
		return models.ParsedCommand{}, err
	}

	return models.ParsedCommand{
		CommandName: "add",
		Arguments: models.AddArguments{
			Description: description,
			Amount:      amount,
		},
	}, nil
}

func parseRemove(args []string) (models.ParsedCommand, error) {
	if len(args) < 1 {
		return models.ParsedCommand{}, &usageError{hint: "Usage: expense-tracker remove <id>"}
	}

	id, err := strconv.ParseInt(strings.TrimSpace(args[0]), 10, 64)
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

// usageError is an unexported sentinel error for usage hints.
type usageError struct {
	hint string
}

func (e *usageError) Error() string {
	return e.hint
}

// IsUsageError reports whether err is a usage hint error (unexported helper).
func isUsageError(err error) (string, bool) {
	if ue, ok := err.(*usageError); ok {
		return ue.hint, true
	}
	return "", false
}

// GetUsageHint returns the usage hint if err is a usage error.
func GetUsageHint(err error) (string, bool) {
	return isUsageError(err)
}
