package algorithms

import (
	"expense-tracker/internal/models"
	"sort"
	"strconv"
	"strings"
)

// GenerateNextID returns the next available ID for a new expense.
// ALG-001: if records is empty, return lastID+1.
// Otherwise return max(max_record_id, lastID) + 1.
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

// ParseAmount parses a raw string amount into int64 cents.
// ALG-002: order of validation checks is strictly enforced.
func ParseAmount(rawInput string) (int64, error) {
	s := strings.TrimSpace(rawInput)
	if s == "" {
		return 0, &models.AppError{
			Code:    1,
			Message: "amount must be a number (e.g., 9.99 or 10).",
		}
	}

	f, err := strconv.ParseFloat(s, 64)
	if err != nil {
		return 0, &models.AppError{
			Code:    1,
			Message: "amount must be a number (e.g., 9.99 or 10).",
		}
	}

	// Check decimal places
	if strings.Contains(s, ".") {
		parts := strings.Split(s, ".")
		if len(parts) == 2 && len(parts[1]) > 2 {
			return 0, &models.AppError{
				Code:    1,
				Message: "amount must have at most two decimal places.",
			}
		}
	}

	if f <= 0 {
		return 0, &models.AppError{
			Code:    1,
			Message: "amount must be greater than zero.",
		}
	}

	// Convert to cents
	cents := int64(f*100 + 0.5)
	return cents, nil
}

// ComputeMonthlySummary groups records by (year, month), sums amounts,
// sorts ascending by (year, month), and returns summary records.
// ALG-003.
func ComputeMonthlySummary(records []models.ExpenseRecord) []models.MonthlySummaryRecord {
	type key struct {
		year  int64
		month int
	}
	totals := make(map[key]int64)
	for _, r := range records {
		// Date format: YYYY-MM-DD
		parts := strings.Split(r.Date, "-")
		if len(parts) < 2 {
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

	summaries := make([]models.MonthlySummaryRecord, 0, len(totals))
	for k, total := range totals {
		summaries = append(summaries, models.MonthlySummaryRecord{
			Year:       k.year,
			Month:      k.month,
			MonthLabel: monthLabel(k.month),
			Total:      total,
		})
	}

	sort.Slice(summaries, func(i, j int) bool {
		if summaries[i].Year != summaries[j].Year {
			return summaries[i].Year < summaries[j].Year
		}
		return summaries[i].Month < summaries[j].Month
	})

	return summaries
}

func monthLabel(m int) string {
	months := []string{
		"January", "February", "March", "April",
		"May", "June", "July", "August",
		"September", "October", "November", "December",
	}
	if m < 1 || m > 12 {
		return "Unknown"
	}
	return months[m-1]
}
