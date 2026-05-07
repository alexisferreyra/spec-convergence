package models

// ExpenseRecord represents a single expense entry.
type ExpenseRecord struct {
	ID          int64  `json:"-"`
	Description string `json:"-"`
	Amount      int64  `json:"-"` // stored in cents
	Date        string `json:"-"` // YYYY-MM-DD
}

// MonthlySummaryRecord represents aggregated expenses for a month.
type MonthlySummaryRecord struct {
	Year       int64
	Month      int
	MonthLabel string
	Total      int64 // cents
}

// ParsedCommand holds the result of parsing CLI arguments.
type ParsedCommand struct {
	CommandName string
	Arguments   interface{}
}

// AddArguments holds arguments for the add command.
type AddArguments struct {
	Description string
	Amount      int64 // cents
}

// RemoveArguments holds arguments for the remove command.
type RemoveArguments struct {
	ExpenseID int64
}

// ListArguments holds arguments for the list command.
type ListArguments struct{}

// SummaryArguments holds arguments for the summary command.
type SummaryArguments struct{}

// HelpArguments holds arguments for the help command.
type HelpArguments struct{}

// AppError is the only exported error type in the codebase.
type AppError struct {
	Code    int    // process exit code
	Message string // human-readable error text
	Err     error  // optional wrapped cause, may be nil
}

func (e *AppError) Error() string {
	return e.Message
}
