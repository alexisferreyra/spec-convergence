// Package storage handles reading and writing expense records to disk.
package storage

import (
	"encoding/json"
	"fmt"
	"math/rand"
	"os"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"

	"expense-tracker/internal/models"
)

// storageFile is the JSON intermediary structure for serialization.
type storageFile struct {
	LastID   int64             `json:"last_id"`
	Expenses []storageExpense  `json:"expenses"`
}

// storageExpense is the JSON representation of a single expense.
type storageExpense struct {
	ID          int64  `json:"id"`
	Description string `json:"description"`
	Amount      string `json:"amount"` // decimal string like "4.50"
	Date        string `json:"date"`
}

// Storage manages expense data persistence.
type Storage struct {
	path string
}

// NewStorage creates a Storage using the default platform-appropriate path.
func NewStorage() *Storage {
	return &Storage{path: defaultStoragePath()}
}

// NewStorageAt creates a Storage using the specified file path.
func NewStorageAt(path string) *Storage {
	return &Storage{path: path}
}

// Load reads all expense records from disk.
// If the file does not exist, it returns (nil, 0, nil).
func (s *Storage) Load() ([]models.ExpenseRecord, int64, error) {
	data, err := os.ReadFile(s.path)
	if err != nil {
		if os.IsNotExist(err) {
			return nil, 0, nil
		}
		return nil, 0, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: cannot read file: %v", err),
			Err:     err,
		}
	}

	var sf storageFile
	if err := json.Unmarshal(data, &sf); err != nil {
		return nil, 0, &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %v", err),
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
	for i, e := range sf.Expenses {
		if e.ID <= 0 {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense at index %d has invalid id", i),
			}
		}
		if e.Description == "" {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense at index %d has empty description", i),
			}
		}
		cents, err := stringToCents(e.Amount)
		if err != nil {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense at index %d has invalid amount: %v", i, err),
				Err:     err,
			}
		}
		if cents <= 0 {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense at index %d has non-positive amount", i),
			}
		}
		if e.Date == "" {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense at index %d has empty date", i),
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

// Save writes all expense records to disk atomically.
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
			Message: fmt.Sprintf("storage file contains invalid data: cannot marshal data: %v", err),
			Err:     err,
		}
	}

	if err := atomicWrite(s.path, data); err != nil {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: cannot write file: %v", err),
			Err:     err,
		}
	}

	return nil
}

// defaultStoragePath returns the platform-appropriate default path for the storage file.
func defaultStoragePath() string {
	if runtime.GOOS == "windows" {
		appData := os.Getenv("APPDATA")
		if appData != "" {
			return filepath.Join(appData, "expense-tracker", "expenses.json")
		}
	} else {
		home, err := os.UserHomeDir()
		if err == nil {
			return filepath.Join(home, ".expense-tracker", "expenses.json")
		}
	}
	return "expenses.json"
}

// atomicWrite writes data to the target path atomically using a temp file and rename.
func atomicWrite(path string, data []byte) error {
	dir := filepath.Dir(path)
	if err := os.MkdirAll(dir, 0700); err != nil {
		return err
	}

	tmpPath := filepath.Join(dir, "_expenses_tmp_"+randomSuffix()+".json")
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

	if err := os.Rename(tmpPath, path); err != nil {
		os.Remove(tmpPath)
		return err
	}

	return nil
}

// randomSuffix generates a short random string for temp file naming.
func randomSuffix() string {
	return strconv.FormatUint(uint64(rand.Int63()), 36)
}

// centsToString converts an int64 cent value to a decimal string like "4.50".
func centsToString(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}

// stringToCents converts a decimal string like "4.50" to int64 cents.
func stringToCents(s string) (int64, error) {
	s = strings.TrimSpace(s)
	if s == "" {
		return 0, fmt.Errorf("empty amount string")
	}

	parts := strings.SplitN(s, ".", 2)
	wholePart, err := strconv.ParseInt(parts[0], 10, 64)
	if err != nil {
		return 0, fmt.Errorf("invalid amount format: %q", s)
	}

	var fracPart int64
	if len(parts) == 2 {
		frac := parts[1]
		if len(frac) == 0 {
			fracPart = 0
		} else if len(frac) == 1 {
			d, err := strconv.ParseInt(frac, 10, 64)
			if err != nil {
				return 0, fmt.Errorf("invalid amount format: %q", s)
			}
			fracPart = d * 10
		} else if len(frac) == 2 {
			d, err := strconv.ParseInt(frac, 10, 64)
			if err != nil {
				return 0, fmt.Errorf("invalid amount format: %q", s)
			}
			fracPart = d
		} else {
			return 0, fmt.Errorf("amount has too many decimal places: %q", s)
		}
	}

	return wholePart*100 + fracPart, nil
}
