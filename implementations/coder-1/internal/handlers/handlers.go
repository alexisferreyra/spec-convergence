// Package handlers implements the business logic for each CLI command.
package handlers

import (
	"fmt"
	"io"
	"time"

	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/formatter"
	"expense-tracker/internal/idgenerator"
	"expense-tracker/internal/models"
	"expense-tracker/internal/storage"
)

// AddExpense adds a new expense with the given description and amount (in cents).
// It writes the success message to w and returns an error on failure.
func AddExpense(w io.Writer, description string, amount int64, store *storage.Storage) error {
	records, lastID, err := store.Load()
	if err != nil {
		return err
	}

	newID := idgenerator.NextID(records, lastID)
	today := time.Now().Format("2006-01-02")

	newRecord := models.ExpenseRecord{
		ID:          newID,
		Description: description,
		Amount:      amount,
		Date:        today,
	}

	records = append(records, newRecord)
	if err := store.Save(records, newID); err != nil {
		return err
	}

	fmt.Fprintln(w, formatter.FormatAddSuccess(newID))
	return nil
}

// RemoveExpense removes the expense with the given ID from storage.
// It writes the success message to w and returns an error if the ID is not found.
func RemoveExpense(w io.Writer, id int64, store *storage.Storage) error {
	records, lastID, err := store.Load()
	if err != nil {
		return err
	}

	idx := -1
	for i, r := range records {
		if r.ID == id {
			idx = i
			break
		}
	}

	if idx < 0 {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("no expense with ID %d found.", id),
		}
	}

	records = append(records[:idx], records[idx+1:]...)
	if err := store.Save(records, lastID); err != nil {
		return err
	}

	fmt.Fprintln(w, formatter.FormatRemoveSuccess(id))
	return nil
}

// ListExpenses writes all expenses to w as a formatted table.
// If there are no expenses, it writes an empty-state message.
func ListExpenses(w io.Writer, store *storage.Storage) error {
	records, _, err := store.Load()
	if err != nil {
		return err
	}

	fmt.Fprintln(w, formatter.FormatExpenseList(records))
	return nil
}

// SummarizeExpenses writes a monthly summary table to w.
// It delegates grouping logic to algorithms.ComputeMonthlySummary.
func SummarizeExpenses(w io.Writer, store *storage.Storage) error {
	records, _, err := store.Load()
	if err != nil {
		return err
	}

	summaries := algorithms.ComputeMonthlySummary(records)
	fmt.Fprintln(w, formatter.FormatMonthlySummary(summaries))
	return nil
}
