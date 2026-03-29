import { apiRequest } from "./api";
import type { AnalyticsResult, MonthlyAchievementSummary } from "../types";

export function fetchNonColocatedLeaders(token: string): Promise<AnalyticsResult> {
  return apiRequest<AnalyticsResult>("/analytics/non-colocated-leaders", { token });
}

export function fetchLeadersNonDirectStaff(token: string): Promise<AnalyticsResult> {
  return apiRequest<AnalyticsResult>("/analytics/leaders-non-direct-staff", { token });
}

export function fetchHighNonDirectRatio(token: string, threshold = 0.2): Promise<AnalyticsResult> {
  return apiRequest<AnalyticsResult>(`/analytics/high-non-direct-staff-ratio?threshold=${threshold}`, {
    token,
  });
}

export function fetchReportingToOrgLeader(
  token: string,
  orgLeaderId?: string
): Promise<AnalyticsResult> {
  const query = orgLeaderId ? `?org_leader_id=${orgLeaderId}` : "";
  return apiRequest<AnalyticsResult>(`/analytics/reporting-to-org-leader${query}`, { token });
}

export function fetchMonthlySummary(token: string, month?: string): Promise<MonthlyAchievementSummary> {
  const query = month ? `?month=${month}` : "";
  return apiRequest<MonthlyAchievementSummary>(`/analytics/monthly-achievements-summary${query}`, { token });
}
