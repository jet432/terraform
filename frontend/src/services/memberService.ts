import { apiRequest } from "./api";
import type { Member, PaginatedResponse } from "../types";

interface ListMembersParams {
  search?: string;
  name?: string;
  role?: string;
  team_id?: string;
  is_leader?: boolean;
  is_direct_staff?: boolean;
  skip?: number;
  limit?: number;
}

function toQueryString(params: Record<string, string | number | boolean | undefined>): string {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== "") {
      query.set(key, String(value));
    }
  });
  const queryString = query.toString();
  return queryString ? `?${queryString}` : "";
}

export function listMembers(
  token: string,
  params: ListMembersParams = {}
): Promise<PaginatedResponse<Member>> {
  return apiRequest<PaginatedResponse<Member>>(`/members${toQueryString(params)}`, { token });
}

export function createMember(
  token: string,
  payload: Omit<Member, "id" | "created_at" | "updated_at">
): Promise<Member> {
  return apiRequest<Member>("/members", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function updateMember(
  token: string,
  memberId: string,
  payload: Partial<Omit<Member, "id" | "created_at" | "updated_at">>
): Promise<Member> {
  return apiRequest<Member>(`/members/${memberId}`, {
    method: "PUT",
    token,
    body: JSON.stringify(payload),
  });
}

export function deleteMember(token: string, memberId: string): Promise<void> {
  return apiRequest<void>(`/members/${memberId}`, { method: "DELETE", token });
}
