package storage

import (
	"os"
	"path/filepath"
	"testing"

	"expense-tracker/internal/models"
)

func TestStorage_MissingFile(t *testing.T) {
	dir := t.TempDir()
	s := NewStorageAt(filepath.Join(dir, "nonexistent.json"))
	records, lastID, err := s.Load()
	if err != nil {
		t.Fatalf("expected nil error for missing file, got: %v", err)
	}
	if len(records) != 0 {
		t.Errorf("expected empty records, got %d", len(records))
	}
	if lastID != 0 {
		t.Errorf("expected lastID=0, got %d", lastID)
	}
}

func TestStorage_CorruptJSON(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "expenses.json")
	os.WriteFile(path, []byte("not-valid-json{{{"), 0600)

	s := NewStorageAt(path)
	_, _, err := s.Load()
	if err == nil {
		t.Fatal("expected error for corrupt JSON, got nil")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Code != 1 {
		t.Errorf("expected code 1, got %d", appErr.Code)
	}
}

func TestStorage_RoundTrip(t *testing.T) {
	dir := t.TempDir()
	s := NewStorageAt(filepath.Join(dir, "expenses.json"))

	records := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 350, Date: "2024-01-15"},
		{ID: 2, Description: "Lunch", Amount: 1250, Date: "2024-01-16"},
	}

	if err := s.Save(records, 2); err != nil {
		t.Fatalf("Save failed: %v", err)
	}

	loaded, lastID, err := s.Load()
	if err != nil {
		t.Fatalf("Load failed: %v", err)
	}

	if lastID != 2 {
		t.Errorf("expected lastID=2, got %d", lastID)
	}
	if len(loaded) != 2 {
		t.Fatalf("expected 2 records, got %d", len(loaded))
	}

	for i, r := range records {
		if loaded[i].ID != r.ID {
			t.Errorf("record %d: ID mismatch: expected %d, got %d", i, r.ID, loaded[i].ID)
		}
		if loaded[i].Description != r.Description {
			t.Errorf("record %d: Description mismatch", i)
		}
		if loaded[i].Amount != r.Amount {
			t.Errorf("record %d: Amount mismatch: expected %d, got %d", i, r.Amount, loaded[i].Amount)
		}
		if loaded[i].Date != r.Date {
			t.Errorf("record %d: Date mismatch", i)
		}
	}
}

func TestStorage_AtomicWrite(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "expenses.json")
	s := NewStorageAt(path)

	records := []models.ExpenseRecord{
		{ID: 1, Description: "Test", Amount: 100, Date: "2024-01-01"},
	}

	if err := s.Save(records, 1); err != nil {
		t.Fatalf("Save failed: %v", err)
	}

	// Verify no temp files remain
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatalf("ReadDir failed: %v", err)
	}
	for _, e := range entries {
		if e.Name() != "expenses.json" {
			t.Errorf("unexpected file left after atomic write: %s", e.Name())
		}
	}

	// Verify the file was written correctly
	if _, err := os.Stat(path); err != nil {
		t.Errorf("storage file not found: %v", err)
	}
}
