// Package algorithms provides core computational logic for the expense tracker.
package algorithms

import (
	"fmt"
	"strings"
	"time"

	"expense-tracker/internal/models"
)

// GenerateNextID computes the next unique ID given existing records and the stored lastID.
// It returns max(lastID, max(existing IDs)) + 1.
func GenerateNextID(existingRecords []models.ExpenseRecord, lastID int64) int64 {
	maxID := lastID
	for _, r := range existingRecords {
		if r.ID > maxID {
			maxID = r.ID
		}
	}
	return maxID + 1
}

// ParseAmount parses a raw string amount and returns the value in cents.
// It validates format, sign, and decimal precision.
func ParseAmount(rawInput string) (int64, error) {
	s := strings.TrimSpace(rawInput)
	if s == "" {
		return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
	}

	// Check for valid numeric characters and at most one decimal point
	dotCount := 0
	for i, ch := range s {
		if ch == '.' {
			dotCount++
			if dotCount > 1 {
				return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
			}
		} else if ch == '-' {
			if i == 0 {
				// negative sign at start is ok for sign check, handled later
				continue
			}
			return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
		} else if ch < '0' || ch > '9' {
			return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
		}
	}

	// Handle negative numbers
	negative := false
	if strings.HasPrefix(s, "-") {
		negative = true
		s = s[1:]
		if s == "" {
			return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
		}
	}

	// Split on decimal point
	parts := strings.SplitN(s, ".", 2)
	intPart := parts[0]
	fracPart := ""
	if len(parts) == 2 {
		fracPart = parts[1]
	}

	// Check decimal places
	if len(fracPart) > 2 {
		return 0, &models.AppError{Code: 1, Message: "amount must have at most two decimal places."}
	}

	// Parse integer part
	if intPart == "" {
		intPart = "0"
	}
	var intVal int64
	for _, ch := range intPart {
		if ch < '0' || ch > '9' {
			return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
		}
		intVal = intVal*10 + int64(ch-'0')
	}

	// Parse fractional part (pad to 2 digits)
	fracPadded := fracPart
	for len(fracPadded) < 2 {
		fracPadded += "0"
	}
	var fracVal int64
	for _, ch := range fracPadded {
		if ch < '0' || ch > '9' {
			return 0, &models.AppError{Code: 1, Message: "amount must be a number (e.g., 9.99 or 10)."}
		}
		fracVal = fracVal*10 + int64(ch-'0')
	}

	cents := intVal*100 + fracVal

	if negative || cents < 0 {
		return 0, &models.AppError{Code: 1, Message: "amount must be greater than zero."}
	}
	if cents == 0 {
		return 0, &models.AppError{Code: 1, Message: "amount must be greater than zero."}
	}

	return cents, nil
}

// ComputeMonthlySummary groups expense records by year and month and returns sorted summaries.
// Results are sorted by year ascending, then month ascending.
func ComputeMonthlySummary(records []models.ExpenseRecord) []models.MonthlySummaryRecord {
	type key struct {
		year  int64
		month int
	}

	totals := make(map[key]int64)
	for _, r := range records {
		t, err := time.Parse("2006-01-02", r.Date)
		if err != nil {
			continue
		}
		k := key{year: int64(t.Year()), month: int(t.Month())}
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

	// Sort by year then month
	for i := 1; i < len(summaries); i++ {
		for j := i; j > 0; j-- {
			a := summaries[j-1]
			b := summaries[j]
			if a.Year > b.Year || (a.Year == b.Year && a.Month > b.Month) {
				summaries[j-1], summaries[j] = summaries[j], summaries[j-1]
			} else {
				break
			}
		}
	}

	return summaries
}

// monthLabel returns the full English month name for a month number (1-12).
func monthLabel(month int) string {
	return fmt.Sprintf("%s", time.Month(month).String())
}
