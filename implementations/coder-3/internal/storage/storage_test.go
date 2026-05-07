package storage

import (
	"os"
	"path/filepath"
	"testing"

	"expense-tracker/internal/models"
)

func TestStorageMissingFile(t *testing.T) {
	tmpDir := t.TempDir()
	store := NewStorageAt(filepath.Join(tmpDir, "nonexistent.json"))

	records, lastID, err := store.Load()
	if err != nil {
		t.Errorf("expected nil error for missing file, got: %v", err)
	}
	if records != nil {
		t.Errorf("expected nil records for missing file, got: %v", records)
	}
	if lastID != 0 {
		t.Errorf("expected lastID=0 for missing file, got: %d", lastID)
	}
}

func TestStorageCorruptJSON(t *testing.T) {
	tmpDir := t.TempDir()
	path := filepath.Join(tmpDir, "expenses.json")
	if err := os.WriteFile(path, []byte("not valid json{{{"), 0600); err != nil {
		t.Fatal(err)
	}

	store := NewStorageAt(path)
	_, _, err := store.Load()
	if err == nil {
		t.Error("expected error for corrupt JSON, got nil")
	}
}

func TestStorageRoundTrip(t *testing.T) {
	tmpDir := t.TempDir()
	path := filepath.Join(tmpDir, "expenses.json")
	store := NewStorageAt(path)

	original := []models.ExpenseRecord{
		{ID: 1, Description: "Coffee", Amount: 450, Date: "2026-01-15"},
		{ID: 2, Description: "Lunch", Amount: 1250, Date: "2026-01-16"},
	}

	if err := store.Save(original, 2); err != nil {
		t.Fatalf("Save failed: %v", err)
	}

	loaded, lastID, err := store.Load()
	if err != nil {
		t.Fatalf("Load failed: %v", err)
	}

	if lastID != 2 {
		t.Errorf("lastID = %d, want 2", lastID)
	}

	if len(loaded) != len(original) {
		t.Fatalf("loaded %d records, want %d", len(loaded), len(original))
	}

	for i, orig := range original {
		got := loaded[i]
		if got.ID != orig.ID || got.Description != orig.Description ||
			got.Amount != orig.Amount || got.Date != orig.Date {
			t.Errorf("record[%d] = %+v, want %+v", i, got, orig)
		}
	}
}

func TestStorageAtomicWrite(t *testing.T) {
	tmpDir := t.TempDir()
	path := filepath.Join(tmpDir, "expenses.json")
	store := NewStorageAt(path)

	records := []models.ExpenseRecord{
		{ID: 1, Description: "Test", Amount: 100, Date: "2026-01-01"},
	}

	if err := store.Save(records, 1); err != nil {
		t.Fatalf("Save failed: %v", err)
	}

	// Verify no temp files left over
	entries, err := os.ReadDir(tmpDir)
	if err != nil {
		t.Fatal(err)
	}
	for _, entry := range entries {
		if name := entry.Name(); name != "expenses.json" {
			t.Errorf("unexpected file left after atomic write: %s", name)
		}
	}

	// Verify the file exists and can be loaded
	loaded, _, err := store.Load()
	if err != nil {
		t.Fatalf("Load after atomic write failed: %v", err)
	}
	if len(loaded) != 1 {
		t.Errorf("expected 1 record, got %d", len(loaded))
	}
}
