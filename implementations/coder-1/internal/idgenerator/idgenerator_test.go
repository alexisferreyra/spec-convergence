package idgenerator

import (
	"testing"

	"expense-tracker/internal/models"
)

func TestNextID_EmptyList(t *testing.T) {
	id := NextID(nil, 0)
	if id != 1 {
		t.Errorf("expected 1, got %d", id)
	}
}

func TestNextID_MultipleItems(t *testing.T) {
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 2}, {ID: 3},
	}
	id := NextID(records, 3)
	if id != 4 {
		t.Errorf("expected 4, got %d", id)
	}
}

func TestNextID_Monotonic(t *testing.T) {
	// After deleting ID 2, lastID=3, remaining=[1,3]
	records := []models.ExpenseRecord{
		{ID: 1}, {ID: 3},
	}
	id := NextID(records, 3)
	if id != 4 {
		t.Errorf("expected 4 (no reuse), got %d", id)
	}
}
