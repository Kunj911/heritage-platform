// apps/frontend/components/ui/Button.test.tsx

import { expect, test, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Button } from "./Button";

test("renders button with children and variant class", () => {
  render(<Button variant="secondary">Click Me</Button>);
  const button = screen.getByRole("button", { name: /Click Me/i });
  expect(button).toBeDefined();
  expect(button.className).toContain("bg-secondary");
});

test("handles click events", () => {
  const handleClick = vi.fn();
  render(<Button onClick={handleClick}>Click Me</Button>);
  const button = screen.getByRole("button", { name: /Click Me/i });
  fireEvent.click(button);
  expect(handleClick).toHaveBeenCalledTimes(1);
});

test("renders loading spinner and disables click when isLoading is true", () => {
  const handleClick = vi.fn();
  render(<Button isLoading onClick={handleClick}>Click Me</Button>);
  const button = screen.getByRole("button");
  expect(button.getAttribute("disabled")).toBeDefined();
  
  fireEvent.click(button);
  expect(handleClick).not.toHaveBeenCalled();
});
