// Package models defines the core data types used throughout the expense tracker.
package models

// ExpenseRecord represents a single expense entry.
type ExpenseRecord struct {
	ID          int64
	Description string
	Amount      int64  // in cents
	Date        string // YYYY-MM-DD
}

// MonthlySummaryRecord represents the total expenses for a specific month and year.
type MonthlySummaryRecord struct {
	Year       int64
	Month      int
	MonthLabel string
	Total      int64 // in cents
}

// ParsedCommand holds the result of parsing CLI arguments.
type ParsedCommand struct {
	CommandName string
	Arguments   interface{}
}

// AddArguments holds the arguments for the add command.
type AddArguments struct {
	Description string
	Amount      int64
}

// RemoveArguments holds the arguments for the remove command.
type RemoveArguments struct {
	ExpenseID int64
}

// ListArguments holds the arguments for the list command (none).
type ListArguments struct{}

// SummaryArguments holds the arguments for the summary command (none).
type SummaryArguments struct{}

// HelpArguments holds the arguments for the help command (none).
type HelpArguments struct{}

// AppError is the only exported error type for the expense tracker.
// Code is the process exit code to use when this error is fatal.
type AppError struct {
	Code    int
	Message string
	Err     error // may be nil
}

// Error implements the error interface.
func (e *AppError) Error() string { return e.Message }
