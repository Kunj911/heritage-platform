// apps/frontend/components/dashboard/DiffViewer.test.tsx

import React from "react";
import { expect, test } from "vitest";
import { render, screen } from "@testing-library/react";
import { DiffViewer } from "./DiffViewer";

test("renders placeholder message when no differences exist", () => {
  const current = { title: "Gateway of India", summary: "Colonial arch" };
  const proposed = { title: "Gateway of India", summary: "Colonial arch" };

  render(<DiffViewer current={current} proposed={proposed} />);

  expect(screen.getByText(/No differences detected between versions/i)).toBeDefined();
});

test("highlights field additions correctly", () => {
  const current = { title: "Gateway of India" };
  const proposed = { title: "Gateway of India", summary: "Colonial arch monument in Mumbai" };

  render(<DiffViewer current={current} proposed={proposed} />);

  expect(screen.getAllByText(/Summary/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/Added/i)).toBeDefined();
  expect(screen.getByText(/Colonial arch monument in Mumbai/i)).toBeDefined();
});

test("highlights field deletions correctly", () => {
  const current = { title: "Gateway of India", summary: "Old summary" };
  const proposed = { title: "Gateway of India" };

  render(<DiffViewer current={current} proposed={proposed} />);

  expect(screen.getAllByText(/Summary/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getAllByText(/Removed/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/Old summary/i)).toBeDefined();
});

test("highlights field modifications correctly", () => {
  const current = { title: "Gateway of India", description: "Original old description text" };
  const proposed = { title: "Gateway of India", description: "Updated proposed description text" };

  render(<DiffViewer current={current} proposed={proposed} />);

  expect(screen.getAllByText(/Description/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/Modified/i)).toBeDefined();
  expect(screen.getByText(/Original old description text/i)).toBeDefined();
  expect(screen.getByText(/Updated proposed description text/i)).toBeDefined();
});
