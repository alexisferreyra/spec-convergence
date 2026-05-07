package algorithms

import (
	"expense-tracker/internal/models"
	"testing"
)

// GenerateNextID tests

func TestGenerateNextID_Empty(t *testing.T) {
	result := GenerateNextID([]models.ExpenseRecord{}, 0)
	if result != 1 {
		t.Errorf("expected 1, got %d", result)
	}
}

func TestGenerateNextID_Existing(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 5}, {ID: 3},
	}
	result := GenerateNextID(records, 0)
	if result != 6 {
		t.Errorf("expected 6, got %d", result)
	}
}

func TestGenerateNextID_Monotonic(t *testing.T) {
	records := []models.ExpenseRecord{{ID: 2}}
	result := GenerateNextID(records, 10)
	if result != 11 {
		t.Errorf("expected 11, got %d", result)
	}
}

// ParseAmount tests

func TestParseAmount_Valid(t *testing.T) {
	tests := []struct {
		input    string
		expected int64
	}{
		{"9.99", 999},
		{"10", 1000},
		{"1.50", 150},
		{"0.01", 1},
		{"100.00", 10000},
	}
	for _, tt := range tests {
		result, err := ParseAmount(tt.input)
		if err != nil {
			t.Errorf("ParseAmount(%q): unexpected error: %v", tt.input, err)
			continue
		}
		if result != tt.expected {
			t.Errorf("ParseAmount(%q): expected %d, got %d", tt.input, tt.expected, result)
		}
	}
}

func TestParseAmount_InvalidAmount(t *testing.T) {
	tests := []string{"abc", "1.2.3", "", "  ", "$5"}
	for _, input := range tests {
		_, err := ParseAmount(input)
		if err == nil {
			t.Errorf("ParseAmount(%q): expected error, got nil", input)
			continue
		}
		appErr, ok := err.(*models.AppError)
		if !ok {
			t.Errorf("ParseAmount(%q): expected *models.AppError, got %T", input, err)
			continue
		}
		if appErr.Message != "amount must be a number (e.g., 9.99 or 10)." {
			t.Errorf("ParseAmount(%q): unexpected message: %q", input, appErr.Message)
		}
	}
}

func TestParseAmount_NegativeAmount(t *testing.T) {
	_, err := ParseAmount("-1.00")
	if err == nil {
		t.Fatal("expected error for negative amount")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must be greater than zero." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseAmount_ZeroAmount(t *testing.T) {
	_, err := ParseAmount("0.00")
	if err == nil {
		t.Fatal("expected error for zero amount")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must be greater than zero." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseAmount_TooManyDecimals(t *testing.T) {
	_, err := ParseAmount("1.234")
	if err == nil {
		t.Fatal("expected error for too many decimal places")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must have at most two decimal places." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

// ComputeMonthlySummary tests

func TestComputeMonthlySummary_EmptyList(t *testing.T) {
	result := ComputeMonthlySummary([]models.ExpenseRecord{})
	if len(result) != 0 {
		t.Errorf("expected empty summary, got %d entries", len(result))
	}
}

func TestComputeMonthlySummary_SingleItem(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 450, Date: "2024-01-15"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 1 {
		t.Fatalf("expected 1 summary, got %d", len(result))
	}
	if result[0].Year != 2024 || result[0].Month != 1 || result[0].Total != 450 {
		t.Errorf("unexpected summary: %+v", result[0])
	}
}

func TestComputeMonthlySummary_MultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Amount: 100, Date: "2024-01-01"},
		{ID: 2, Amount: 200, Date: "2024-01-15"},
		{ID: 3, Amount: 300, Date: "2024-02-01"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 2 {
		t.Fatalf("expected 2 summaries, got %d", len(result))
	}
	if result[0].Month != 1 || result[0].Total != 300 {
		t.Errorf("January: expected total 300, got %d", result[0].Total)
	}
	if result[1].Month != 2 || result[1].Total != 300 {
		t.Errorf("February: expected total 300, got %d", result[1].Total)
	}
}

func TestComputeMonthlySummary_MonthlyFilter(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Amount: 500, Date: "2023-12-01"},
		{ID: 2, Amount: 100, Date: "2024-01-01"},
		{ID: 3, Amount: 200, Date: "2024-01-15"},
	}
	result := ComputeMonthlySummary(records)
	if len(result) != 2 {
		t.Fatalf("expected 2 summaries, got %d", len(result))
	}
	// Sorted by year/month: 2023-12, 2024-01
	if result[0].Year != 2023 || result[0].Month != 12 || result[0].Total != 500 {
		t.Errorf("2023-12: unexpected %+v", result[0])
	}
	if result[1].Year != 2024 || result[1].Month != 1 || result[1].Total != 300 {
		t.Errorf("2024-01: unexpected %+v", result[1])
	}
}
