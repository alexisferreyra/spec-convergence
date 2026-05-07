package idgenerator

import (
	"expense-tracker/internal/models"
	"testing"
)

func TestEmptyList(t *testing.T) {
	result := NextID([]models.ExpenseRecord{}, 0)
	if result != 1 {
		t.Errorf("expected 1, got %d", result)
	}
}

func TestEmptyListWithLastID(t *testing.T) {
	result := NextID([]models.ExpenseRecord{}, 5)
	if result != 6 {
		t.Errorf("expected 6, got %d", result)
	}
}

func TestMultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Description: "a", Amount: 100, Date: "2024-01-01"},
		{ID: 3, Description: "b", Amount: 200, Date: "2024-01-02"},
		{ID: 2, Description: "c", Amount: 300, Date: "2024-01-03"},
	}
	result := NextID(records, 0)
	if result != 4 {
		t.Errorf("expected 4, got %d", result)
	}
}

func TestMonotonicIncrement(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1, Description: "a", Amount: 100, Date: "2024-01-01"},
	}
	// lastID is higher than any record ID
	result := NextID(records, 10)
	if result != 11 {
		t.Errorf("expected 11, got %d", result)
	}
}
