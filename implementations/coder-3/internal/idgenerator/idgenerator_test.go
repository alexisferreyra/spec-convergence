package idgenerator

import (
	"testing"

	"expense-tracker/internal/models"
)

func TestNextIDEmptyList(t *testing.T) {
	result := NextID([]models.ExpenseRecord{}, 0)
	if result != 1 {
		t.Errorf("expected 1, got %d", result)
	}
}

func TestNextIDMultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 5}, {ID: 3},
	}
	result := NextID(records, 0)
	if result != 6 {
		t.Errorf("expected 6, got %d", result)
	}
}

func TestNextIDMonotonic(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 2},
	}
	// lastID=10 is higher than max record ID
	result := NextID(records, 10)
	if result != 11 {
		t.Errorf("expected 11, got %d", result)
	}
}
