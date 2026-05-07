package handlers

import (
	"path/filepath"
	"strings"
	"testing"

	"expense-tracker/internal/models"
	"expense-tracker/internal/storage"
)

func newTestStorage(t *testing.T) *storage.Storage {
	t.Helper()
	tmpDir := t.TempDir()
	return storage.NewStorageAt(filepath.Join(tmpDir, "expenses.json"))
}

func TestAddExpenseValid(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	err := AddExpense(&buf, "Coffee", 450, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "Expense added successfully") {
		t.Errorf("unexpected output: %q", output)
	}
	if !strings.Contains(output, "ID: 1") {
		t.Errorf("expected ID 1 in output: %q", output)
	}
}

func TestAddExpenseMultiple(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	_ = AddExpense(&buf, "Coffee", 450, store)
	buf.Reset()
	err := AddExpense(&buf, "Lunch", 1250, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "ID: 2") {
		t.Errorf("expected ID 2 in output: %q", output)
	}
}

func TestRemoveExpenseValid(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	_ = AddExpense(&buf, "Coffee", 450, store)
	buf.Reset()

	err := RemoveExpense(&buf, 1, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "removed successfully") {
		t.Errorf("unexpected output: %q", output)
	}
}

func TestRemoveExpenseNotFound(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	err := RemoveExpense(&buf, 999, store)
	if err == nil {
		t.Fatal("expected error for non-existent id")
	}

	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatal("expected AppError")
	}
	if !strings.Contains(appErr.Message, "no expense with ID 999 found.") {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestListExpensesEmptyList(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	err := ListExpenses(&buf, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "No expenses recorded.") {
		t.Errorf("unexpected output: %q", output)
	}
}

func TestListExpensesMultipleItems(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	_ = AddExpense(&buf, "Coffee", 450, store)
	_ = AddExpense(&buf, "Lunch", 1250, store)
	buf.Reset()

	err := ListExpenses(&buf, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "Coffee") || !strings.Contains(output, "Lunch") {
		t.Errorf("unexpected output: %q", output)
	}
}

func TestSummarizeExpensesEmptyList(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	err := SummarizeExpenses(&buf, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "No expense data to summarize.") {
		t.Errorf("unexpected output: %q", output)
	}
}

func TestSummarizeExpensesMonthlyFilter(t *testing.T) {
	store := newTestStorage(t)
	var buf strings.Builder

	_ = AddExpense(&buf, "Coffee", 450, store)
	_ = AddExpense(&buf, "Lunch", 1250, store)
	buf.Reset()

	err := SummarizeExpenses(&buf, store)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	output := buf.String()
	if !strings.Contains(output, "Month") {
		t.Errorf("expected Month header in output: %q", output)
	}
}
