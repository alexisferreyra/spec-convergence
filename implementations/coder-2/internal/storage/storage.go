package storage

import (
	"encoding/json"
	"expense-tracker/internal/models"
	"fmt"
	"math/rand"
	"os"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
)

// storageFile is the unexported intermediary struct for JSON serialization.
type storageFile struct {
	LastID   int64              `json:"last_id"`
	Expenses []storageExpense   `json:"expenses"`
}

type storageExpense struct {
	ID          int64  `json:"id"`
	Description string `json:"description"`
	Amount      string `json:"amount"` // decimal string, e.g. "4.50"
	Date        string `json:"date"`   // YYYY-MM-DD
}

// Storage manages persistence of expense records.
type Storage struct {
	path string
}

// NewStorage creates a Storage using the default path.
func NewStorage() *Storage {
	return &Storage{path: defaultStoragePath()}
}

// NewStorageAt creates a Storage at a specific path.
func NewStorageAt(path string) *Storage {
	return &Storage{path: path}
}

// Load reads and returns all expense records and the lastID from storage.
// Returns (empty, 0, nil) if the file does not exist.
// Returns an error if the file is corrupt or invalid.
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

	// Inline validation
	if sf.LastID < 0 {
		return nil, 0, &models.AppError{
			Code:    1,
			Message: "storage file contains invalid data: last_id must be non-negative",
		}
	}

	records := make([]models.ExpenseRecord, 0, len(sf.Expenses))
	for _, e := range sf.Expenses {
		if e.ID <= 0 {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: fmt.Sprintf("storage file contains invalid data: expense ID must be positive, got %d", e.ID),
			}
		}
		if strings.TrimSpace(e.Description) == "" {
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
				Message: fmt.Sprintf("storage file contains invalid data: expense amount must be positive, got %q", e.Amount),
			}
		}
		if e.Date == "" {
			return nil, 0, &models.AppError{
				Code:    1,
				Message: "storage file contains invalid data: expense date must not be empty",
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

// Save persists all expense records and lastID to storage atomically.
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

	if err := atomicWrite(s.path, data); err != nil {
		return &models.AppError{
			Code:    1,
			Message: fmt.Sprintf("storage file contains invalid data: %s", err.Error()),
			Err:     err,
		}
	}

	return nil
}

func defaultStoragePath() string {
	if runtime.GOOS == "windows" {
		appData := os.Getenv("APPDATA")
		return filepath.Join(appData, "expense-tracker", "expenses.json")
	}
	home, err := os.UserHomeDir()
	if err != nil {
		home = "."
	}
	return filepath.Join(home, ".expense-tracker", "expenses.json")
}

func atomicWrite(path string, data []byte) error {
	dir := filepath.Dir(path)
	if err := os.MkdirAll(dir, 0700); err != nil {
		return err
	}

	tmpPath := path + ".tmp." + randomSuffix()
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

func randomSuffix() string {
	return strconv.FormatUint(uint64(rand.Uint32()), 16)
}

func centsToString(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}

func stringToCents(s string) (int64, error) {
	s = strings.TrimSpace(s)
	if !strings.Contains(s, ".") {
		v, err := strconv.ParseInt(s, 10, 64)
		if err != nil {
			return 0, err
		}
		return v * 100, nil
	}
	parts := strings.Split(s, ".")
	if len(parts) != 2 {
		return 0, fmt.Errorf("invalid amount format")
	}
	whole, err := strconv.ParseInt(parts[0], 10, 64)
	if err != nil {
		return 0, err
	}
	fracStr := parts[1]
	if len(fracStr) > 2 {
		return 0, fmt.Errorf("too many decimal places")
	}
	for len(fracStr) < 2 {
		fracStr += "0"
	}
	frac, err := strconv.ParseInt(fracStr, 10, 64)
	if err != nil {
		return 0, err
	}
	return whole*100 + frac, nil
}
