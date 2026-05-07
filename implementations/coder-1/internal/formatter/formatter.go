// Package formatter provides functions to format expense data for display.
package formatter

import (
	"fmt"
	"strings"

	"expense-tracker/internal/models"
)

// FormatExpenseList formats a slice of expense records as a text table.
// Returns the table string or an empty-state message if no records exist.
func FormatExpenseList(records []models.ExpenseRecord) string {
	if len(records) == 0 {
		return "No expenses recorded."
	}

	var sb strings.Builder
	sb.WriteString(fmt.Sprintf("%-4s  %-10s  %-20s  %s\n", "ID", "Date", "Description", "Amount"))
	for _, r := range records {
		sb.WriteString(fmt.Sprintf("%-4d  %-10s  %-20s  %s\n",
			r.ID,
			r.Date,
			r.Description,
			formatCents(r.Amount),
		))
	}
	return strings.TrimRight(sb.String(), "\n")
}

// FormatMonthlySummary formats a slice of monthly summaries as a text table.
// Returns the table string or an empty-state message if no summaries exist.
func FormatMonthlySummary(summaries []models.MonthlySummaryRecord) string {
	if len(summaries) == 0 {
		return "No expense data to summarize."
	}

	var sb strings.Builder
	sb.WriteString(fmt.Sprintf("%-13s  %-6s  %s\n", "Month", "Year", "Total"))
	for _, s := range summaries {
		sb.WriteString(fmt.Sprintf("%-13s  %-6d  %s\n",
			s.MonthLabel,
			s.Year,
			formatCents(s.Total),
		))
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

// FormatError returns an error message prefixed with "Error: ".
func FormatError(message string) string {
	return fmt.Sprintf("Error: %s", message)
}

// FormatEmpty returns a formatted empty-state message.
func FormatEmpty(message string) string {
	return message
}

// formatCents converts cents to a display string with 2 decimal places.
func formatCents(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}
