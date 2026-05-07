package parser

import (
	"expense-tracker/internal/models"
	"testing"
)

func TestParseArgv_Add_Valid(t *testing.T) {
	cmd, err := ParseArgv([]string{"add", "Coffee", "4.50"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "add" {
		t.Errorf("expected 'add', got %q", cmd.CommandName)
	}
	args, ok := cmd.Arguments.(models.AddArguments)
	if !ok {
		t.Fatal("expected AddArguments")
	}
	if args.Description != "Coffee" {
		t.Errorf("expected 'Coffee', got %q", args.Description)
	}
	if args.Amount != 450 {
		t.Errorf("expected 450 cents, got %d", args.Amount)
	}
}

func TestParseArgv_Add_MissingArgs(t *testing.T) {
	_, err := ParseArgv([]string{"add"})
	if err == nil {
		t.Fatal("expected error for missing args")
	}
	hint, ok := GetUsageHint(err)
	if !ok {
		t.Fatalf("expected usage hint error, got %T: %v", err, err)
	}
	if hint != "Usage: expense-tracker add <description> <amount>" {
		t.Errorf("unexpected hint: %q", hint)
	}
}

func TestParseArgv_Add_InvalidAmount(t *testing.T) {
	_, err := ParseArgv([]string{"add", "Coffee", "abc"})
	if err == nil {
		t.Fatal("expected error for invalid amount")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must be a number (e.g., 9.99 or 10)." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseArgv_Add_NegativeAmount(t *testing.T) {
	_, err := ParseArgv([]string{"add", "Coffee", "-5.00"})
	if err == nil {
		t.Fatal("expected error for negative amount")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "amount must be greater than zero." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseArgv_Add_EmptyDescription(t *testing.T) {
	_, err := ParseArgv([]string{"add", "   ", "4.50"})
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

func TestParseArgv_Remove_Valid(t *testing.T) {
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
		t.Errorf("expected ExpenseID 5, got %d", args.ExpenseID)
	}
}

func TestParseArgv_Remove_MissingArgs(t *testing.T) {
	_, err := ParseArgv([]string{"remove"})
	if err == nil {
		t.Fatal("expected error for missing args")
	}
	hint, ok := GetUsageHint(err)
	if !ok {
		t.Fatalf("expected usage hint error, got %T", err)
	}
	if hint != "Usage: expense-tracker remove <id>" {
		t.Errorf("unexpected hint: %q", hint)
	}
}

func TestParseArgv_Remove_InvalidID(t *testing.T) {
	_, err := ParseArgv([]string{"remove", "abc"})
	if err == nil {
		t.Fatal("expected error for invalid ID")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "ID must be a positive integer." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}

func TestParseArgv_List(t *testing.T) {
	cmd, err := ParseArgv([]string{"list"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "list" {
		t.Errorf("expected 'list', got %q", cmd.CommandName)
	}
	if _, ok := cmd.Arguments.(models.ListArguments); !ok {
		t.Error("expected ListArguments")
	}
}

func TestParseArgv_Summary(t *testing.T) {
	cmd, err := ParseArgv([]string{"summary"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "summary" {
		t.Errorf("expected 'summary', got %q", cmd.CommandName)
	}
}

func TestParseArgv_Help(t *testing.T) {
	cmd, err := ParseArgv([]string{"help"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help', got %q", cmd.CommandName)
	}
}

func TestParseArgv_BareInvocation(t *testing.T) {
	cmd, err := ParseArgv([]string{})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cmd.CommandName != "help" {
		t.Errorf("expected 'help' for bare invocation, got %q", cmd.CommandName)
	}
}

func TestParseArgv_Unknown(t *testing.T) {
	_, err := ParseArgv([]string{"foo"})
	if err == nil {
		t.Fatal("expected error for unknown command")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Code != 1 {
		t.Errorf("expected exit code 1, got %d", appErr.Code)
	}
}

func TestParseArgv_DashHelp_IsUnknown(t *testing.T) {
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

func TestParseArgv_ShortHelp_IsUnknown(t *testing.T) {
	_, err := ParseArgv([]string{"-h"})
	if err == nil {
		t.Fatal("expected error for -h")
	}
	appErr, ok := err.(*models.AppError)
	if !ok {
		t.Fatalf("expected *models.AppError, got %T", err)
	}
	if appErr.Message != "unknown command '-h'. Run 'expense-tracker help' for usage." {
		t.Errorf("unexpected message: %q", appErr.Message)
	}
}
