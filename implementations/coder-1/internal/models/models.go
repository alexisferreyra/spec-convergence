// Package models defines the core data structures used throughout the expense tracker.
package models

// ExpenseRecord represents a single expense entry.
type ExpenseRecord struct {
	ID          int64  `json:"id"`
	Description string `json:"description"`
	Amount      int64  `json:"amount"` // stored in cents
	Date        string `json:"date"`   // YYYY-MM-DD
}

// MonthlySummaryRecord represents aggregated expenses for a single month.
type MonthlySummaryRecord struct {
	Year       int64  `json:"year"`
	Month      int    `json:"month"`
	MonthLabel string `json:"month_label"`
	Total      int64  `json:"total"` // in cents
}

// AddArguments holds arguments for the add command.
type AddArguments struct {
	Description string
	Amount      int64 // in cents
}

// RemoveArguments holds arguments for the remove command.
type RemoveArguments struct {
	ExpenseID int64
}

// ListArguments holds arguments for the list command (none needed).
type ListArguments struct{}

// SummaryArguments holds arguments for the summary command (none needed).
type SummaryArguments struct{}

// HelpArguments holds arguments for the help command (none needed).
type HelpArguments struct{}

// ParsedCommand represents a parsed CLI command with its arguments.
type ParsedCommand struct {
	CommandName string
	Arguments   interface{}
}

// AppError is the only exported error type in the codebase.
// It implements the error interface and carries an exit code, message, and optional cause.
type AppError struct {
	Code    int    // process exit code
	Message string // human-readable error text
	Err     error  // optional wrapped cause, may be nil
}

// Error implements the error interface.
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Message + ": " + e.Err.Error()
	}
	return e.Message
}

// Unwrap returns the wrapped cause error, enabling errors.Is/As chaining.
func (e *AppError) Unwrap() error {
	return e.Err
}
