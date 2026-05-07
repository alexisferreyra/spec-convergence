package algorithms

import (
	"testing"

	"expense-tracker/internal/models"
)

func TestGenerateNextID(t *testing.T) {
	tests := []struct {
		name    string
		records []models.ExpenseRecord
		lastID  int64
		want    int64
	}{
		{
			name:    "EmptyList",
			records: []models.ExpenseRecord{},
			lastID:  0,
			want:    1,
		},
		{
			name: "MultipleItems",
			records: []models.ExpenseRecord{
				{ID: 1}, {ID: 3}, {ID: 2},
			},
			lastID: 0,
			want:   4,
		},
		{
			name: "monotonic_lastID_higher",
			records: []models.ExpenseRecord{
				{ID: 1},
			},
			lastID: 5,
			want:   6,
		},
		{
			name: "monotonic_record_higher",
			records: []models.ExpenseRecord{
				{ID: 10},
			},
			lastID: 3,
			want:   11,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := GenerateNextID(tt.records, tt.lastID)
			if got != tt.want {
				t.Errorf("GenerateNextID() = %d, want %d", got, tt.want)
			}
		})
	}
}

func TestParseAmount(t *testing.T) {
	tests := []struct {
		name      string
		input     string
		wantCents int64
		wantErr   bool
		errMsg    string
	}{
		{
			name:      "valid integer",
			input:     "10",
			wantCents: 1000,
		},
		{
			name:      "valid decimal",
			input:     "4.50",
			wantCents: 450,
		},
		{
			name:      "valid one decimal",
			input:     "4.5",
			wantCents: 450,
		},
		{
			name:    "invalid empty",
			input:   "",
			wantErr: true,
			errMsg:  "amount must be a number (e.g., 9.99 or 10).",
		},
		{
			name:    "invalid whitespace",
			input:   "   ",
			wantErr: true,
			errMsg:  "amount must be a number (e.g., 9.99 or 10).",
		},
		{
			name:    "invalid non-numeric",
			input:   "abc",
			wantErr: true,
			errMsg:  "amount must be a number (e.g., 9.99 or 10).",
		},
		{
			name:    "invalid too many decimals",
			input:   "4.123",
			wantErr: true,
			errMsg:  "amount must have at most two decimal places.",
		},
		{
			name:    "negative amount",
			input:   "-5.00",
			wantErr: true,
			errMsg:  "amount must be greater than zero.",
		},
		{
			name:    "zero amount",
			input:   "0",
			wantErr: true,
			errMsg:  "amount must be greater than zero.",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := ParseAmount(tt.input)
			if tt.wantErr {
				if err == nil {
					t.Errorf("ParseAmount(%q) expected error, got nil", tt.input)
					return
				}
				if tt.errMsg != "" && err.Error() != tt.errMsg {
					t.Errorf("ParseAmount(%q) error = %q, want %q", tt.input, err.Error(), tt.errMsg)
				}
				return
			}
			if err != nil {
				t.Errorf("ParseAmount(%q) unexpected error: %v", tt.input, err)
				return
			}
			if got != tt.wantCents {
				t.Errorf("ParseAmount(%q) = %d, want %d", tt.input, got, tt.wantCents)
			}
		})
	}
}

func TestComputeMonthlySummary(t *testing.T) {
	t.Run("EmptyList", func(t *testing.T) {
		result := ComputeMonthlySummary([]models.ExpenseRecord{})
		if len(result) != 0 {
			t.Errorf("expected empty result, got %d items", len(result))
		}
	})

	t.Run("SingleItem", func(t *testing.T) {
		records := []models.ExpenseRecord{
			{ID: 1, Description: "Coffee", Amount: 450, Date: "2026-01-15"},
		}
		result := ComputeMonthlySummary(records)
		if len(result) != 1 {
			t.Fatalf("expected 1 item, got %d", len(result))
		}
		if result[0].Year != 2026 || result[0].Month != 1 || result[0].Total != 450 {
			t.Errorf("unexpected result: %+v", result[0])
		}
		if result[0].MonthLabel != "January" {
			t.Errorf("expected MonthLabel 'January', got %q", result[0].MonthLabel)
		}
	})

	t.Run("MultipleItems", func(t *testing.T) {
		records := []models.ExpenseRecord{
			{ID: 1, Amount: 500, Date: "2026-01-10"},
			{ID: 2, Amount: 300, Date: "2026-01-20"},
			{ID: 3, Amount: 1000, Date: "2026-02-05"},
		}
		result := ComputeMonthlySummary(records)
		if len(result) != 2 {
			t.Fatalf("expected 2 items, got %d", len(result))
		}
		// Should be sorted chronologically
		if result[0].Month != 1 || result[0].Total != 800 {
			t.Errorf("unexpected January result: %+v", result[0])
		}
		if result[1].Month != 2 || result[1].Total != 1000 {
			t.Errorf("unexpected February result: %+v", result[1])
		}
	})

	t.Run("MonthlyFilter", func(t *testing.T) {
		records := []models.ExpenseRecord{
			{ID: 1, Amount: 500, Date: "2025-12-31"},
			{ID: 2, Amount: 300, Date: "2026-01-01"},
			{ID: 3, Amount: 700, Date: "2026-01-31"},
		}
		result := ComputeMonthlySummary(records)
		if len(result) != 2 {
			t.Fatalf("expected 2 month groups, got %d", len(result))
		}
		if result[0].Year != 2025 || result[0].Month != 12 {
			t.Errorf("expected 2025-12 first, got %+v", result[0])
		}
		if result[1].Total != 1000 {
			t.Errorf("expected Jan total 1000, got %d", result[1].Total)
		}
	})
}
