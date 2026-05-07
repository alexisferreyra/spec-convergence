package storage

import (
	"expense-tracker/internal/models"
	"os"
	"path/filepath"
	"testing"
)

func TestMissingFile(t *testing.T) {
	dir := t.TempDir()
	s := NewStorageAt(filepath.Join(dir, "nonexistent.json"))
	records, lastID, err := s.Load()
	if err != nil {
		t.Fatalf("expected no error for missing file, got: %v", err)
	}
	if len(records) != 0 {
		t.Errorf("expected empty records, got %d", len(records))
	}
	if lastID != 0 {
		t.Errorf("expected lastID 0, got %d", lastID)
	}
}

func TestCorruptJSON(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "expenses.json")
	if err := os.WriteFile(path, []byte("not valid json{{{"), 0600); err != nil {
		t.Fatal(err)
	}
	s := NewStorageAt(path)
	_, _, err := s.Load()
	if err == nil {
		t.Fatal("expected error for corrupt JSON, got nil")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message == "" {
		t.Error("expected non-empty error message")
	}
}

func TestRoundTrip(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "expenses.json")
	s := NewStorageAt(path)

	records := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 450, Date: "2024-01-15"},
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
		t.Errorf("expected lastID 2, got %d", lastID)
	}
	if len(loaded) != len(records) {
		t.Fatalf("expected %d records, got %d", len(records), len(loaded))
	}
	for i, r := range records {
		if loaded[i].ID != r.ID {
			t.Errorf("record %d: ID mismatch: want %d, got %d", i, r.ID, loaded[i].ID)
		}
		if loaded[i].Description != r.Description {
			t.Errorf("record %d: Description mismatch: want %q, got %q", i, r.Description, loaded[i].Description)
		}
		if loaded[i].Amount != r.Amount {
			t.Errorf("record %d: Amount mismatch: want %d, got %d", i, r.Amount, loaded[i].Amount)
		}
		if loaded[i].Date != r.Date {
			t.Errorf("record %d: Date mismatch: want %q, got %q", i, r.Date, loaded[i].Date)
		}
	}
}

func TestAtomicWrite(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "expenses.json")
	s := NewStorageAt(path)

	records := []models.ExpenseRecord{
		{ID: 1, Description: "Test", Amount: 100, Date: "2024-01-01"},
	}

	if err := s.Save(records, 1); err != nil {
		t.Fatalf("Save failed: %v", err)
	}

	// Verify the file exists and no temp files are left
	if _, err := os.Stat(path); err != nil {
		t.Errorf("expected file to exist: %v", err)
	}
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatal(err)
	}
	for _, entry := range entries {
		if entry.Name() != "expenses.json" {
			t.Errorf("unexpected file left: %s", entry.Name())
		}
	}
}
