// Package formatter provides functions for formatting expense data as human-readable strings.
package formatter

import (
	"fmt"
	"strings"

	"expense-tracker/internal/models"
)

// FormatExpenseList formats a slice of expense records as a table string.
// Returns a header + data rows. If records is empty, returns the empty message.
func FormatExpenseList(records []models.ExpenseRecord) string {
	if len(records) == 0 {
		return FormatEmpty("No expenses recorded.")
	}

	var sb strings.Builder
	sb.WriteString(fmt.Sprintf("%-4s %-10s %-20s %s\n", "ID", "Date", "Description", "Amount"))
	for _, r := range records {
		amountStr := fmt.Sprintf("%d.%02d", r.Amount/100, r.Amount%100)
		sb.WriteString(fmt.Sprintf("%-4d %-10s %-20s %s\n", r.ID, r.Date, r.Description, amountStr))
	}
	return strings.TrimRight(sb.String(), "\n")
}

// FormatMonthlySummary formats a slice of monthly summary records as a table string.
// Returns a header + data rows. If summaries is empty, returns the empty message.
func FormatMonthlySummary(summaries []models.MonthlySummaryRecord) string {
	if len(summaries) == 0 {
		return FormatEmpty("No expense data to summarize.")
	}

	var sb strings.Builder
	sb.WriteString(fmt.Sprintf("%-13s %-7s %s\n", "Month", "Year", "Total"))
	for _, s := range summaries {
		totalStr := fmt.Sprintf("%d.%02d", s.Total/100, s.Total%100)
		sb.WriteString(fmt.Sprintf("%-13s %-7d %s\n", s.MonthLabel, s.Year, totalStr))
	}
	return strings.TrimRight(sb.String(), "\n")
}

// FormatAddSuccess returns the success message for adding an expense.
func FormatAddSuccess(expenseID int64) string {
	return fmt.Sprintf("Expense added successfully (ID: %d)", expenseID)
}

// FormatRemoveSuccess returns the success message for removing an expense.
func FormatRemoveSuccess(expenseID int64) string {
	return fmt.Sprintf("Expense %d removed successfully.", expenseID)
}

// FormatError returns the error message with the "Error: " prefix.
func FormatError(message string) string {
	return "Error: " + message
}

// FormatEmpty returns the message unchanged (used for empty state messages).
func FormatEmpty(message string) string {
	return message
}
