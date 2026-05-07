package formatter

import (
	"strings"
	"testing"

	"expense-tracker/internal/models"
)

func TestFormatExpenseList_EmptyList(t *testing.T) {
	result := FormatExpenseList(nil)
	if result != "No expenses recorded." {
		t.Errorf("unexpected result: %q", result)
	}
}

func TestFormatExpenseList_SingleItem(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Date: "2024-01-15", Description: "Coffee", Amount: 350},
	}
	result := FormatExpenseList(records)
	if !strings.Contains(result, "ID") {
		t.Error("expected header row with 'ID'")
	}
	if !strings.Contains(result, "Coffee") {
		t.Error("expected description 'Coffee'")
	}
	if !strings.Contains(result, "3.50") {
		t.Error("expected amount '3.50'")
	}
}

func TestFormatExpenseList_MultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Date: "2024-01-15", Description: "Coffee", Amount: 350},
		{ID: 2, Date: "2024-01-16", Description: "Lunch", Amount: 1250},
	}
	result := FormatExpenseList(records)
	lines := strings.Split(result, "\n")
	// header + 2 data rows
	if len(lines) < 3 {
		t.Errorf("expected at least 3 lines, got %d", len(lines))
	}
}

func TestFormatMonthlySummary_EmptyList(t *testing.T) {
	result := FormatMonthlySummary(nil)
	if result != "No expense data to summarize." {
		t.Errorf("unexpected result: %q", result)
	}
}

func TestFormatMonthlySummary_MultipleItems(t *testing.T) {
	summaries := []models.MonthlySummaryRecord{
		{Year: 2024, Month: 1, MonthLabel: "January", Total: 800},
		{Year: 2024, Month: 2, MonthLabel: "February", Total: 200},
	}
	result := FormatMonthlySummary(summaries)
	if !strings.Contains(result, "January") {
		t.Error("expected 'January' in output")
	}
	if !strings.Contains(result, "8.00") {
		t.Error("expected '8.00' in output")
	}
}

func TestFormatAddSuccess(t *testing.T) {
	result := FormatAddSuccess(42)
	expected := "Expense added successfully (ID: 42)"
	if result != expected {
		t.Errorf("expected %q, got %q", expected, result)
	}
}

func TestFormatRemoveSuccess(t *testing.T) {
	result := FormatRemoveSuccess(7)
	expected := "Expense 7 removed successfully."
	if result != expected {
		t.Errorf("expected %q, got %q", expected, result)
	}
}

func TestFormatError(t *testing.T) {
	result := FormatError("something went wrong")
	expected := "Error: something went wrong"
	if result != expected {
		t.Errorf("expected %q, got %q", expected, result)
	}
}

func TestFormatEmpty(t *testing.T) {
	msg := "Nothing here."
	result := FormatEmpty(msg)
	if result != msg {
		t.Errorf("expected %q, got %q", msg, result)
	}
}
