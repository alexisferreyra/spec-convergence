// Package storage handles persistence of expense records to disk.
package storage

import (
	"encoding/json"
	"fmt"
	"math/rand"
	"os"
	"path/filepath"
	"runtime"
	"strconv"

	"expense-tracker/internal/models"
)

// storageFile is the unexported struct used for JSON serialization.
type storageFile struct {
	LastID   int64              `json:"last_id"`
	Expenses []storageExpense   `json:"expenses"`
}

// storageExpense is the JSON representation of an expense (amount as decimal string).
type storageExpense struct {
	ID          int64  `json:"id"`
	Description string `json:"description"`
	Amount      string `json:"amount"` // decimal string e.g. "4.50"
	Date        string `json:"date"`
}

// Storage manages reading and writing the expense data file.
type Storage struct {
	path string
}

// NewStorage creates a Storage using the default OS-appropriate path.
func NewStorage() *Storage {
	return &Storage{path: defaultStoragePath()}
}

// NewStorageAt creates a Storage using the specified file path.
func NewStorageAt(path string) *Storage {
	return &Storage{path: path}
}

// Load reads the storage file and returns all expense records along with the last ID.
// If the file does not exist, it returns an empty slice and 0 with no error.
func (s *Storage) Load() ([]models.ExpenseRecord, int64, error) {
	data, err := os.ReadFile(s.path)
	if err != nil {
		if os.IsNotExist(err) {
			return []models.ExpenseRecord{}, 0, nil
		}
		return nil, 0, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	var sf storageFile
	if err := json.Unmarshal(data, &sf); err != nil {
		return nil, 0, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	// Inline JSON validation
	if sf.LastID < 0 {
		return nil, 0, &models.AppError{
			Code:    1,
			Message: "storage file contains invalid data: last_id must be non-negative",
		}
	}
	if sf.Expenses == nil {
		sf.Expenses = []storageExpense{}
	}

	records := make([]models.ExpenseRecord, 0, len(sf.Expenses))
	for _, e := range sf.Expenses {
		if e.ID <= 0 {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense ID must be positive, got %d", e.ID),
			}
		}
		if e.Description == "" {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: "storage file contains invalid data: expense description must not be empty",
			}
		}
		cents, err := stringToCents(e.Amount)
		if err != nil {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: invalid amount %q: %s", e.Amount, err.Error()),
				Err:     err,
			}
		}
		if cents <= 0 {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: amount must be positive, got %q", e.Amount),
			}
		}
		records = append(records, models.ExpenseRecord{
			ID:          e.ID,
			Description: e.Description,
			Amount:      cents,
			Date:        e.Date,
		})
	}

	return records, sf.LastID, nil
}

// Save writes the expense records and last ID to the storage file atomically.
func (s *Storage) Save(records []models.ExpenseRecord, lastID int64) error {
	expenses := make([]storageExpense, len(records))
	for i, r := range records {
		expenses[i] = storageExpense{
			ID:          r.ID,
			Description: r.Description,
			Amount:      centsToString(r.Amount),
			Date:        r.Date,
		}
	}

	sf := storageFile{
		LastID:   lastID,
		Expenses: expenses,
	}

	data, err := json.MarshalIndent(sf, "", "  ")
	if err != nil {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	if err := os.MkdirAll(filepath.Dir(s.path), 0700); err != nil {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	if err := atomicWrite(s.path, data); err != nil {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	return nil
}

// defaultStoragePath returns the OS-appropriate default path for the storage file.
func defaultStoragePath() string {
	if runtime.GOOS == "windows" {
		appdata := os.Getenv("APPDATA")
		if appdata == "" {
			appdata = os.Getenv("USERPROFILE")
		}
		return filepath.Join(appdata, "expense-tracker", "expenses.json")
	}
	home, err := os.UserHomeDir()
	if err != nil {
		home = os.Getenv("HOME")
	}
	return filepath.Join(home, ".expense-tracker", "expenses.json")
}

// atomicWrite writes data to path atomically by writing to a temp file and renaming.
func atomicWrite(path string, data []byte) error {
	dir := filepath.Dir(path)
	tmpPath := filepath.Join(dir, ".expense-tracker-tmp-"+randomSuffix())

	f, err := os.OpenFile(tmpPath, os.O_WRONLY|os.O_CREATE|os.O_TRUNC, 0600)
	if err != nil {
		return err
	}

	if _, err := f.Write(data); err != nil {
		f.Close()
		os.Remove(tmpPath)
		return err
	}

	if err := f.Sync(); err != nil {
		f.Close()
		os.Remove(tmpPath)
		return err
	}

	if err := f.Close(); err != nil {
		os.Remove(tmpPath)
		return err
	}

	return os.Rename(tmpPath, path)
}

// randomSuffix generates a short random string for temp file naming.
func randomSuffix() string {
	return strconv.FormatInt(rand.Int63(), 16)
}

// centsToString converts an int64 cents value to a decimal string (e.g. 450 → "4.50").
func centsToString(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}

// stringToCents converts a decimal string to int64 cents (e.g. "4.50" → 450).
func stringToCents(s string) (int64, error) {
	if s == "" {
		return 0, fmt.Errorf("empty amount string")
	}

	dotIdx := -1
	for i, ch := range s {
		if ch == '.' {
			if dotIdx >= 0 {
				return 0, fmt.Errorf("multiple decimal points")
			}
			dotIdx = i
		} else if ch < '0' || ch > '9' {
			return 0, fmt.Errorf("invalid character %q", ch)
		}
	}

	if dotIdx < 0 {
		// No decimal point
		val, err := strconv.ParseInt(s, 10, 64)
		if err != nil {
			return 0, err
		}
		return val * 100, nil
	}

	intPart := s[:dotIdx]
	fracPart := s[dotIdx+1:]

	if len(fracPart) > 2 {
		return 0, fmt.Errorf("too many decimal places")
	}

	if intPart == "" {
		intPart = "0"
	}

	intVal, err := strconv.ParseInt(intPart, 10, 64)
	if err != nil {
		return 0, err
	}

	// Pad frac to 2 digits
	for len(fracPart) < 2 {
		fracPart += "0"
	}
	fracVal, err := strconv.ParseInt(fracPart, 10, 64)
	if err != nil {
		return 0, err
	}

	return intVal*100 + fracVal, nil
}
