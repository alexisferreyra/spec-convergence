package formatter

import (
	"expense-tracker/internal/models"
	"strings"
	"testing"
)

func TestFormatExpenseList_EmptyList(t *testing.T) {
	result := FormatExpenseList([]models.ExpenseRecord{})
	if result != "No expenses recorded." {
		t.Errorf("expected 'No expenses recorded.', got %q", result)
	}
}

func TestFormatExpenseList_SingleItem(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 450, Date: "2024-01-15"},
	}
	result := FormatExpenseList(records)
	if !strings.Contains(result, "ID") {
		t.Error("expected header 'ID'")
	}
	if !strings.Contains(result, "Date") {
		t.Error("expected header 'Date'")
	}
	if !strings.Contains(result, "Description") {
		t.Error("expected header 'Description'")
	}
	if !strings.Contains(result, "Amount") {
		t.Error("expected header 'Amount'")
	}
	if !strings.Contains(result, "Coffee") {
		t.Error("expected 'Coffee' in output")
	}
	if !strings.Contains(result, "4.50") {
		t.Error("expected '4.50' in output")
	}
}

func TestFormatExpenseList_MultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 450, Date: "2024-01-15"},
		{ID: 2, Description: "Lunch", Amount: 1250, Date: "2024-01-16"},
	}
	result := FormatExpenseList(records)
	lines := strings.Split(result, "\n")
	// header + 2 data rows = 3 lines
	if len(lines) != 3 {
		t.Errorf("expected 3 lines, got %d: %q", len(lines), result)
	}
}

func TestFormatMonthlySummary_EmptyList(t *testing.T) {
	result := FormatMonthlySummary([]models.MonthlySummaryRecord{})
	if result != "No expense data to summarize." {
		t.Errorf("expected 'No expense data to summarize.', got %q", result)
	}
}

func TestFormatMonthlySummary_MultipleItems(t *testing.T) {
	summaries := []models.MonthlySummaryRecord{
		{Year: 2024, Month: 1, MonthLabel: "January", Total: 1000},
		{Year: 2024, Month: 2, MonthLabel: "February", Total: 2000},
	}
	result := FormatMonthlySummary(summaries)
	if !strings.Contains(result, "January") {
		t.Error("expected 'January' in output")
	}
	if !strings.Contains(result, "February") {
		t.Error("expected 'February' in output")
	}
	if !strings.Contains(result, "10.00") {
		t.Error("expected '10.00' in output")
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
	msg := "No data found."
	result := FormatEmpty(msg)
	if result != msg {
		t.Errorf("expected %q, got %q", msg, result)
	}
}
