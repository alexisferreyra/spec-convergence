// Package algorithms implements the core business logic algorithms for the expense tracker.
package algorithms

import (
	"fmt"
	"math"
	"sort"
	"strconv"
	"strings"

	"expense-tracker/internal/models"
)

// GenerateNextID generates the next unique ID for a new expense record.
// It returns max(current_max_id, lastID) + 1, or lastID+1 if records is empty.
func GenerateNextID(existingRecords []models.ExpenseRecord, lastID int64) int64 {
	if len(existingRecords) == 0 {
		return lastID + 1
	}
	currentMax := existingRecords[0].ID
	for _, r := range existingRecords[1:] {
		if r.ID > currentMax {
			currentMax = r.ID
		}
	}
	if lastID > currentMax {
		currentMax = lastID
	}
	return currentMax + 1
}

// ParseAmount parses a raw string amount and returns the value in cents.
// The input is expected to be a decimal number like "4.50" or "10".
func ParseAmount(rawInput string) (int64, error) {
	trimmed := strings.TrimSpace(rawInput)
	if trimmed == "" {
		return 0, fmt.Errorf("amount must be a number (e.g., 9.99 or 10).")
	}

	parsed, err := strconv.ParseFloat(trimmed, 64)
	if err != nil {
		return 0, fmt.Errorf("amount must be a number (e.g., 9.99 or 10).")
	}

	// Check decimal places using string analysis
	dotIdx := strings.Index(trimmed, ".")
	if dotIdx >= 0 {
		decimals := trimmed[dotIdx+1:]
		if len(decimals) > 2 {
			return 0, fmt.Errorf("amount must have at most two decimal places.")
		}
	}

	cents := int64(math.Round(parsed * 100))
	if cents <= 0 {
		return 0, fmt.Errorf("amount must be greater than zero.")
	}

	return cents, nil
}

// ComputeMonthlySummary groups expense records by year and month, sums the amounts,
// and returns the results sorted chronologically ascending.
func ComputeMonthlySummary(records []models.ExpenseRecord) []models.MonthlySummaryRecord {
	type key struct {
		year  int64
		month int
	}

	totals := make(map[key]int64)
	for _, r := range records {
		parts := strings.SplitN(r.Date, "-", 3)
		if len(parts) != 3 {
			continue
		}
		year, err := strconv.ParseInt(parts[0], 10, 64)
		if err != nil {
			continue
		}
		month, err := strconv.Atoi(parts[1])
		if err != nil {
			continue
		}
		k := key{year: year, month: month}
		totals[k] += r.Amount
	}

	result := make([]models.MonthlySummaryRecord, 0, len(totals))
	for k, total := range totals {
		result = append(result, models.MonthlySummaryRecord{
			Year:       k.year,
			Month:      k.month,
			MonthLabel: monthLabel(k.month),
			Total:      total,
		})
	}

	sort.Slice(result, func(i, j int) bool {
		if result[i].Year != result[j].Year {
			return result[i].Year < result[j].Year
		}
		return result[i].Month < result[j].Month
	})

	return result
}

// monthLabel returns the full month name for a given month number (1-12).
func monthLabel(m int) string {
	months := []string{
		"January", "February", "March", "April", "May", "June",
		"July", "August", "September", "October", "November", "December",
	}
	if m < 1 || m > 12 {
		return ""
	}
	return months[m-1]
}
