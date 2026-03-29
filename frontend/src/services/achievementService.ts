import { apiRequest } from "./api";
import type { Achievement, PaginatedResponse } from "../types";

interface ListAchievementsParams {
  search?: string;
  team_id?: string;
  month?: string;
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

export function listAchievements(
  token: string,
  params: ListAchievementsParams = {}
): Promise<PaginatedResponse<Achievement>> {
  return apiRequest<PaginatedResponse<Achievement>>(`/achievements${toQueryString(params)}`, { token });
}

export function createAchievement(
  token: string,
  payload: Omit<Achievement, "id" | "created_at" | "updated_at">
): Promise<Achievement> {
  return apiRequest<Achievement>("/achievements", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function updateAchievement(
  token: string,
  achievementId: string,
  payload: Partial<Omit<Achievement, "id" | "created_at" | "updated_at">>
): Promise<Achievement> {
  return apiRequest<Achievement>(`/achievements/${achievementId}`, {
    method: "PUT",
    token,
    body: JSON.stringify(payload),
  });
}

export function deleteAchievement(token: string, achievementId: string): Promise<void> {
  return apiRequest<void>(`/achievements/${achievementId}`, { method: "DELETE", token });
}
