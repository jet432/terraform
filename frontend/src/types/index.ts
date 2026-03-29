export type MetadataValue = string | number | boolean;

export type Role = "admin" | "manager" | "viewer";

export interface User {
  id: string;
  email: string;
  role: Role;
  managed_team_ids: string[];
  metadata: Record<string, MetadataValue>;
  created_at: string;
  updated_at: string;
}

export interface Team {
  id: string;
  name: string;
  location: string;
  leader_id: string | null;
  metadata: Record<string, MetadataValue>;
  created_at: string;
  updated_at: string;
}

export interface Member {
  id: string;
  name: string;
  role: string;
  team_id: string;
  is_leader: boolean;
  is_direct_staff: boolean;
  reports_to_member_id: string | null;
  metadata: Record<string, MetadataValue>;
  created_at: string;
  updated_at: string;
}

export interface Achievement {
  id: string;
  team_id: string;
  month: string;
  description: string;
  metadata: Record<string, MetadataValue>;
  created_at: string;
  updated_at: string;
}

export interface PaginatedResponse<T> {
  total: number;
  skip: number;
  limit: number;
  items: T[];
}

export interface AnalyticsResult {
  count: number;
  teams: Array<Record<string, unknown>>;
}

export interface MonthlyAchievementItem {
  team_id: string;
  total_achievements: number;
  descriptions: string[];
}

export interface MonthlyAchievementSummary {
  count: number;
  summary: MonthlyAchievementItem[];
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: Role;
  user: User;
}
