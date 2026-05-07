// Package idgenerator provides ID generation for expense records.
package idgenerator

import (
	"expense-tracker/internal/algorithms"
	"expense-tracker/internal/models"
)

// NextID generates the next unique ID for a new expense record.
// It delegates to algorithms.GenerateNextID.
func NextID(existingRecords []models.ExpenseRecord, lastID int64) int64 {
	return algorithms.GenerateNextID(existingRecords, lastID)
}
