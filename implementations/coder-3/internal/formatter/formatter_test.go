package formatter

import (
	"strings"
	"testing"

	"expense-tracker/internal/models"
)

func TestFormatExpenseList(t *testing.T) {
	t.Run("EmptyList", func(t *testing.T) {
		result := FormatExpenseList([]models.ExpenseRecord{})
		if result != "No expenses recorded." {
			t.Errorf("unexpected empty result: %q", result)
		}
	})

	t.Run("SingleItem", func(t *testing.T) {
		records := []models.ExpenseRecord{
			{ID: 1, Description: "Coffee", Amount: 150, Date: "2026-01-15"},
		}
		result := FormatExpenseList(records)
		if !strings.Contains(result, "Coffee") {
			t.Errorf("result should contain description: %q", result)
		}
		if !strings.Contains(result, "1.50") {
			t.Errorf("result should contain formatted amount: %q", result)
		}
		if !strings.Contains(result, "ID") {
			t.Errorf("result should contain header: %q", result)
		}
	})

	t.Run("MultipleItems", func(t *testing.T) {
		records := []models.ExpenseRecord{
			{ID: 1, Description: "Coffee", Amount: 150, Date: "2026-01-15"},
			{ID: 2, Description: "Lunch", Amount: 1250, Date: "2026-01-16"},
		}
		result := FormatExpenseList(records)
		if !strings.Contains(result, "Coffee") || !strings.Contains(result, "Lunch") {
			t.Errorf("result should contain both descriptions: %q", result)
		}
		if !strings.Contains(result, "1.50") || !strings.Contains(result, "12.50") {
			t.Errorf("result should contain both amounts: %q", result)
		}
	})
}

func TestFormatMonthlySummary(t *testing.T) {
	t.Run("EmptyList", func(t *testing.T) {
		result := FormatMonthlySummary([]models.MonthlySummaryRecord{})
		if result != "No expense data to summarize." {
			t.Errorf("unexpected empty result: %q", result)
		}
	})

	t.Run("MultipleItems", func(t *testing.T) {
		summaries := []models.MonthlySummaryRecord{
			{Year: 2026, Month: 1, MonthLabel: "January", Total: 4575},
			{Year: 2026, Month: 2, MonthLabel: "February", Total: 1000},
		}
		result := FormatMonthlySummary(summaries)
		if !strings.Contains(result, "January") {
			t.Errorf("result should contain January: %q", result)
		}
		if !strings.Contains(result, "45.75") {
			t.Errorf("result should contain 45.75: %q", result)
		}
		if !strings.Contains(result, "Month") {
			t.Errorf("result should contain header: %q", result)
		}
	})
}

func TestFormatAddSuccess(t *testing.T) {
	result := FormatAddSuccess(42)
	if result != "Expense added successfully (ID: 42)" {
		t.Errorf("unexpected result: %q", result)
	}
}

func TestFormatRemoveSuccess(t *testing.T) {
	result := FormatRemoveSuccess(7)
	if result != "Expense 7 removed successfully." {
		t.Errorf("unexpected result: %q", result)
	}
}

func TestFormatError(t *testing.T) {
	result := FormatError("something went wrong.")
	if result != "Error: something went wrong." {
		t.Errorf("unexpected result: %q", result)
	}
}

func TestFormatEmpty(t *testing.T) {
	msg := "No expenses recorded."
	result := FormatEmpty(msg)
	if result != msg {
		t.Errorf("FormatEmpty should return message unchanged, got %q", result)
	}
}
