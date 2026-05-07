package parser

import (
	"testing"

	"expense-tracker/internal/models"
)

// add command tests

func TestParseAdd_Valid(t *testing.T) {
	cmd, err := ParseArgv([]string{"add", "Coffee", "3.50"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "add" {
		t.Errorf("expected 'add', got %q", cmd.CommandName)
	}
	args, ok := cmd.Arguments.(models.AddArguments)
	if !ok {
		t.Fatalf("expected AddArguments, got %T", cmd.Arguments)
	}
	if args.Description != "Coffee" {
		t.Errorf("expected 'Coffee', got %q", args.Description)
	}
	if args.Amount != 350 {
		t.Errorf("expected 350 cents, got %d", args.Amount)
	}
}

func TestParseAdd_MissingArgs(t *testing.T) {
	_, err := ParseArgv([]string{"add"})
	if err == nil {
		t.Fatal("expected error for missing args")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "Usage: expense-tracker add <description> <amount>" {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseAdd_InvalidAmount(t *testing.T) {
	_, err := ParseArgv([]string{"add", "Coffee", "abc"})
	if err == nil {
		t.Fatal("expected error for invalid amount")
	}
}

func TestParseAdd_NegativeAmount(t *testing.T) {
	_, err := ParseArgv([]string{"add", "Coffee", "-5.00"})
	if err == nil {
		t.Fatal("expected error for negative amount")
	}
}

func TestParseAdd_EmptyDescription(t *testing.T) {
	_, err := ParseArgv([]string{"add", "  ", "5.00"})
	if err == nil {
		t.Fatal("expected error for empty description")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "description must not be empty." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

// remove command tests

func TestParseRemove_Valid(t *testing.T) {
	cmd, err := ParseArgv([]string{"remove", "5"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	args, ok := cmd.Arguments.(models.RemoveArguments)
	if !ok {
		t.Fatalf("expected RemoveArguments, got %T", cmd.Arguments)
	}
	if args.ExpenseID != 5 {
		t.Errorf("expected ExpenseID=5, got %d", args.ExpenseID)
	}
}

func TestParseRemove_MissingArgs(t *testing.T) {
	_, err := ParseArgv([]string{"remove"})
	if err == nil {
		t.Fatal("expected error for missing args")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "Usage: expense-tracker remove <id>" {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseRemove_InvalidID(t *testing.T) {
	_, err := ParseArgv([]string{"remove", "abc"})
	if err == nil {
		t.Fatal("expected error for invalid ID")
	}
}

// list, summary, help, unknown

func TestParseList(t *testing.T) {
	cmd, err := ParseArgv([]string{"list"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "list" {
		t.Errorf("expected 'list', got %q", cmd.CommandName)
	}
}

func TestParseSummary(t *testing.T) {
	cmd, err := ParseArgv([]string{"summary"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "summary" {
		t.Errorf("expected 'summary', got %q", cmd.CommandName)
	}
}

func TestParseHelp(t *testing.T) {
	cmd, err := ParseArgv([]string{"help"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help', got %q", cmd.CommandName)
	}
}

func TestParseBareInvocation(t *testing.T) {
	cmd, err := ParseArgv([]string{})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help' for bare invocation, got %q", cmd.CommandName)
	}
}

func TestParseUnknownCommand(t *testing.T) {
	_, err := ParseArgv([]string{"unknown-cmd"})
	if err == nil {
		t.Fatal("expected error for unknown command")
	}
}

func TestParseDashHelp(t *testing.T) {
	// --help is NOT a valid command
	_, err := ParseArgv([]string{"--help"})
	if err == nil {
		t.Fatal("expected error for --help")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "unknown command '--help'. Run 'expense-tracker help' for usage." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseDashH(t *testing.T) {
	// -h is NOT a valid command
	_, err := ParseArgv([]string{"-h"})
	if err == nil {
		t.Fatal("expected error for -h")
	}
}
