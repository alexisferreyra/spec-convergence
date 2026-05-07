package idgenerator

import (
	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
)

// NextID returns the next available ID for a new expense record.
func NextID(existingRecords []models.ExpenseRecord, lastID int64) int64 {
	return algorithms.GenerateNextID(existingRecords, lastID)
}
