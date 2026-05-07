package algorithms

import (
	"testing"

	"expense-tracker/internal/models"
)

// Tests for GenerateNextID

func TestGenerateNextID_Empty(t *testing.T) {
	id := GenerateNextID(nil, 0)
	if id != 1 {
		t.Errorf("expected 1, got %d", id)
	}
}

func TestGenerateNextID_Existing(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 3}, {ID: 2},
	}
	id := GenerateNextID(records, 3)
	if id != 4 {
		t.Errorf("expected 4, got %d", id)
	}
}

func TestGenerateNextID_Monotonic(t *testing.T) {
	// Simulate delete: records had IDs 1,2,3; 2 was deleted; lastID=3
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 3},
	}
	id := GenerateNextID(records, 3)
	if id != 4 {
		t.Errorf("expected 4 (no reuse after delete), got %d", id)
	}
}

// Tests for ParseAmount

func TestParseAmount_Valid(t *testing.T) {
	cases := []struct {
		input    string
		expected int64
	}{
		{"9.99", 999},
		{"10", 1000},
		{"0.01", 1},
		{"100.00", 10000},
		{"1.5", 150},
	}
	for _, c := range cases {
		got, err := ParseAmount(c.input)
		if err != nil {
			t.Errorf("ParseAmount(%q): unexpected error: %v", c.input, err)
			continue
		}
		if got != c.expected {
			t.Errorf("ParseAmount(%q): expected %d, got %d", c.input, c.expected, got)
		}
	}
}

func TestParseAmount_InvalidAmount(t *testing.T) {
	cases := []string{"abc", "1.2.3", "1a", ""}
	for _, c := range cases {
		_, err := ParseAmount(c)
		if err == nil {
			t.Errorf("ParseAmount(%q): expected error, got nil", c)
		}
	}
}

func TestParseAmount_NegativeAmount(t *testing.T) {
	_, err := ParseAmount("-5.00")
	if err == nil {
		t.Error("expected error for negative amount")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Errorf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must be greater than zero." {
		t.Errorf("unexpected message: %s", appErr.Message)
	}
}

func TestParseAmount_ZeroAmount(t *testing.T) {
	_, err := ParseAmount("0.00")
	if err == nil {
		t.Error("expected error for zero amount")
	}
}

// Tests for ComputeMonthlySummary

func TestComputeMonthlySummary_EmptyList(t *testing.T) {
	result := ComputeMonthlySummary(nil)
	if len(result) != 0 {
		t.Errorf("expected empty slice, got %v", result)
	}
}

func TestComputeMonthlySummary_SingleItem(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Amount: 500, Date: "2024-01-15"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 1 {
		t.Fatalf("expected 1 summary, got %d", len(result))
	}
	if result[0].Total != 500 {
		t.Errorf("expected 500 cents, got %d", result[0].Total)
	}
	if result[0].Month != 1 {
		t.Errorf("expected month 1, got %d", result[0].Month)
	}
}

func TestComputeMonthlySummary_MultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Amount: 500, Date: "2024-01-15"},
		{ID: 2, Amount: 300, Date: "2024-01-20"},
		{ID: 3, Amount: 200, Date: "2024-02-10"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 2 {
		t.Fatalf("expected 2 summaries, got %d", len(result))
	}
	if result[0].Month != 1 || result[0].Total != 800 {
		t.Errorf("January: expected 800, got %d", result[0].Total)
	}
	if result[1].Month != 2 || result[1].Total != 200 {
		t.Errorf("February: expected 200, got %d", result[1].Total)
	}
}

func TestComputeMonthlySummary_MonthlyFilter(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Amount: 100, Date: "2023-12-01"},
		{ID: 2, Amount: 200, Date: "2024-01-01"},
		{ID: 3, Amount: 300, Date: "2024-01-31"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 2 {
		t.Fatalf("expected 2 groups, got %d", len(result))
	}
	// Should be sorted: 2023-Dec first, then 2024-Jan
	if result[0].Year != 2023 || result[0].Month != 12 {
		t.Errorf("expected 2023-12 first, got %d-%d", result[0].Year, result[0].Month)
	}
	if result[1].Year != 2024 || result[1].Total != 500 {
		t.Errorf("expected 2024-Jan total=500, got year=%d total=%d", result[1].Year, result[1].Total)
	}
}
