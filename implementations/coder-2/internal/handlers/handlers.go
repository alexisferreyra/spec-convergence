package handlers

import (
	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/formatter"
	"expense-tracker/internal/idgenerator"
	"expense-tracker/internal/models"
	"expense-tracker/internal/storage"
	"fmt"
	"io"
	"time"
)

// AddExpense adds a new expense with the given description and amount (in cents).
func AddExpense(w io.Writer, description string, amount int64, store *storage.Storage) error {
	records, lastID, err := store.Load()
	if err != nil {
		return err
	}

	newID := idgenerator.NextID(records, lastID)
	now := time.Now().Format("2006-01-02")

	record := models.ExpenseRecord{
		ID:          newID,
		Description: description,
		Amount:      amount,
		Date:        now,
	}

	records = append(records, record)
	if err := store.Save(records, newID); err != nil {
		return err
	}

	fmt.Fprintln(w, formatter.FormatAddSuccess(newID))
	return nil
}

// RemoveExpense removes the expense with the given ID.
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

	if idx == -1 {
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

// ListExpenses lists all expenses.
func ListExpenses(w io.Writer, store *storage.Storage) error {
	records, _, err := store.Load()
	if err != nil {
		return err
	}

	fmt.Fprintln(w, formatter.FormatExpenseList(records))
	return nil
}

// SummarizeExpenses shows the monthly expense summary.
func SummarizeExpenses(w io.Writer, store *storage.Storage) error {
	records, _, err := store.Load()
	if err != nil {
		return err
	}

	summaries := algorithms.ComputeMonthlySummary(records)
	fmt.Fprintln(w, formatter.FormatMonthlySummary(summaries))
	return nil
}
