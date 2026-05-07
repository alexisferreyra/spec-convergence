// Package idgenerator provides ID generation for expense records.
package idgenerator

import (
	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
)

// NextID returns the next available unique ID for a new expense record.
// It delegates to the algorithms package to ensure consistent behavior.
func NextID(existingRecords []models.ExpenseRecord, lastID int64) int64 {
	return algorithms.GenerateNextID(existingRecords, lastID)
}
