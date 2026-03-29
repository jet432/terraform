import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DashboardPage } from "./DashboardPage";

vi.mock("../hooks/useAuth", () => ({
  useAuth: () => ({ token: "test-token" }),
}));

vi.mock("../services/analyticsService", () => ({
  fetchNonColocatedLeaders: vi.fn().mockResolvedValue({ count: 2, teams: [] }),
  fetchLeadersNonDirectStaff: vi.fn().mockResolvedValue({ count: 1, teams: [] }),
  fetchHighNonDirectRatio: vi.fn().mockResolvedValue({ count: 3, teams: [] }),
  fetchReportingToOrgLeader: vi.fn().mockResolvedValue({ count: 4, teams: [] }),
  fetchMonthlySummary: vi.fn().mockResolvedValue({ count: 1, summary: [{ team_id: "t1", total_achievements: 2, descriptions: ["A", "B"] }] }),
}));

describe("DashboardPage", () => {
  it("renders analytics cards from service responses", async () => {
    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByText("Non-co-located leaders")).toBeInTheDocument();
      expect(screen.getByText("2")).toBeInTheDocument();
      expect(screen.getByText("Leaders non-direct staff")).toBeInTheDocument();
      expect(screen.getByText("4")).toBeInTheDocument();
    });
  });
});
