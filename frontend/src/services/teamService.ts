import { apiRequest } from "./api";
import type { PaginatedResponse, Team } from "../types";

interface ListTeamsParams {
  search?: string;
  name?: string;
  location?: string;
  leader_id?: string;
  skip?: number;
  limit?: number;
}

function toQueryString(params: Record<string, string | number | undefined>): string {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== "") {
      query.set(key, String(value));
    }
  });
  const queryString = query.toString();
  return queryString ? `?${queryString}` : "";
}

export function listTeams(token: string, params: ListTeamsParams = {}): Promise<PaginatedResponse<Team>> {
  return apiRequest<PaginatedResponse<Team>>(`/teams${toQueryString(params)}`, { token });
}

export function createTeam(
  token: string,
  payload: Pick<Team, "name" | "location" | "leader_id" | "metadata">
): Promise<Team> {
  return apiRequest<Team>("/teams", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function updateTeam(
  token: string,
  teamId: string,
  payload: Partial<Pick<Team, "name" | "location" | "leader_id" | "metadata">>
): Promise<Team> {
  return apiRequest<Team>(`/teams/${teamId}`, {
    method: "PUT",
    token,
    body: JSON.stringify(payload),
  });
}

export function deleteTeam(token: string, teamId: string): Promise<void> {
  return apiRequest<void>(`/teams/${teamId}`, { method: "DELETE", token });
}
