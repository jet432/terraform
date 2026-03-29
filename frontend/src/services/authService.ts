import { apiRequest } from "./api";
import type { LoginResponse, MetadataValue, Role, User } from "../types";

export interface RegisterPayload {
  email: string;
  password: string;
  role: Role;
  managed_team_ids: string[];
  metadata: Record<string, MetadataValue>;
}

export function login(email: string, password: string): Promise<LoginResponse> {
  return apiRequest<LoginResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function register(payload: RegisterPayload, token: string): Promise<User> {
  return apiRequest<User>("/auth/register", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}
