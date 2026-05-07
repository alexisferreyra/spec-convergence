package parser

import (
	"testing"

	"expense-tracker/internal/models"
)

func TestParseArgvAdd(t *testing.T) {
	t.Run("valid", func(t *testing.T) {
		cmd, err := ParseArgv([]string{"add", "Coffee", "4.50"})
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if cmd.CommandName != "add" {
			t.Errorf("expected command 'add', got %q", cmd.CommandName)
		}
		args, ok := cmd.Arguments.(models.AddArguments)
		if !ok {
			t.Fatal("expected AddArguments")
		}
		if args.Description != "Coffee" {
			t.Errorf("expected description 'Coffee', got %q", args.Description)
		}
		if args.Amount != 450 {
			t.Errorf("expected amount 450, got %d", args.Amount)
		}
	})

	t.Run("MissingArgs", func(t *testing.T) {
		_, err := ParseArgv([]string{"add"})
		if err == nil {
			t.Error("expected error for missing args")
		}
	})

	t.Run("InvalidAmount", func(t *testing.T) {
		_, err := ParseArgv([]string{"add", "Coffee", "abc"})
		if err == nil {
			t.Error("expected error for invalid amount")
		}
	})

	t.Run("NegativeAmount", func(t *testing.T) {
		_, err := ParseArgv([]string{"add", "Coffee", "-5.00"})
		if err == nil {
			t.Error("expected error for negative amount")
		}
	})

	t.Run("EmptyDescription", func(t *testing.T) {
		_, err := ParseArgv([]string{"add", "", "4.50"})
		if err == nil {
			t.Error("expected error for empty description")
		}
		appErr, ok := err.(*models.AppError)
		if !ok {
			t.Fatal("expected AppError")
		}
		if appErr.Message != "description must not be empty." {
			t.Errorf("unexpected message: %q", appErr.Message)
		}
	})
}

func TestParseArgvRemove(t *testing.T) {
	t.Run("valid", func(t *testing.T) {
		cmd, err := ParseArgv([]string{"remove", "5"})
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if cmd.CommandName != "remove" {
			t.Errorf("expected 'remove', got %q", cmd.CommandName)
		}
		args, ok := cmd.Arguments.(models.RemoveArguments)
		if !ok {
			t.Fatal("expected RemoveArguments")
		}
		if args.ExpenseID != 5 {
			t.Errorf("expected ID 5, got %d", args.ExpenseID)
		}
	})

	t.Run("MissingArgs", func(t *testing.T) {
		_, err := ParseArgv([]string{"remove"})
		if err == nil {
			t.Error("expected error for missing id")
		}
	})

	t.Run("InvalidID", func(t *testing.T) {
		_, err := ParseArgv([]string{"remove", "abc"})
		if err == nil {
			t.Error("expected error for invalid id")
		}
	})

	t.Run("NegativeID", func(t *testing.T) {
		_, err := ParseArgv([]string{"remove", "-1"})
		if err == nil {
			t.Error("expected error for negative id")
		}
	})
}

func TestParseArgvList(t *testing.T) {
	cmd, err := ParseArgv([]string{"list"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "list" {
		t.Errorf("expected 'list', got %q", cmd.CommandName)
	}
}

func TestParseArgvSummary(t *testing.T) {
	cmd, err := ParseArgv([]string{"summary"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "summary" {
		t.Errorf("expected 'summary', got %q", cmd.CommandName)
	}
}

func TestParseArgvHelp(t *testing.T) {
	cmd, err := ParseArgv([]string{"help"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help', got %q", cmd.CommandName)
	}
}

func TestParseArgvUnknown(t *testing.T) {
	tests := []struct {
		name string
		args []string
	}{
		{"unknown command", []string{"foo"}},
		{"--help flag", []string{"--help"}},
		{"-h flag", []string{"-h"}},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			_, err := ParseArgv(tt.args)
			if err == nil {
				t.Errorf("expected error for args %v", tt.args)
			}
		})
	}
}

func TestParseArgvBareInvocation(t *testing.T) {
	cmd, err := ParseArgv([]string{})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help' for bare invocation, got %q", cmd.CommandName)
	}
}
