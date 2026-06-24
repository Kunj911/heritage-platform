import { expect, test } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Input } from "./Input";

test("renders with label and input", () => {
  render(<Input label="Email" placeholder="Enter email" />);
  expect(screen.getByLabelText("Email")).toBeDefined();
  expect(screen.getByPlaceholderText("Enter email")).toBeDefined();
});

test("shows error message", () => {
  render(<Input label="Password" error="Required field" />);
  expect(screen.getByRole("alert")).toBeDefined();
  expect(screen.getByText("Required field")).toBeDefined();
});

test("shows helper text when no error", () => {
  render(<Input label="Name" helperText="Your full name" />);
  expect(screen.getByText("Your full name")).toBeDefined();
});

test("does not show helper when error is present", () => {
  render(<Input label="Name" error="Error!" helperText="Helper" />);
  expect(screen.getByRole("alert")).toBeDefined();
  expect(screen.queryByText("Helper")).toBeNull();
});

test("forwards value changes", () => {
  let val = "";
  render(<Input label="Test" onChange={(e) => { val = e.target.value; }} />);
  const input = screen.getByLabelText("Test");
  fireEvent.change(input, { target: { value: "hello" } });
  expect(val).toBe("hello");
});

test("applies aria attributes for error state", () => {
  render(<Input label="Field" error="Bad value" />);
  const input = screen.getByLabelText("Field");
  expect(input.getAttribute("aria-invalid")).toBe("true");
  expect(input.getAttribute("aria-describedby")).toBeTruthy();
});
