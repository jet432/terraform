import { Alert } from "@mui/material";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { AuthProvider } from "../hooks/useAuth";
import { ProtectedRoute } from "./ProtectedRoute";

function renderProtectedRoute(initialPath: string) {
  return render(
    <AuthProvider>
      <MemoryRouter initialEntries={[initialPath]}>
        <Routes>
          <Route path="/login" element={<Alert severity="info">Login Page</Alert>} />
          <Route
            path="/"
            element={
              <ProtectedRoute roles={["admin"]}>
                <Alert severity="success">Protected Content</Alert>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    </AuthProvider>
  );
}

describe("ProtectedRoute", () => {
  it("redirects unauthenticated users to login", () => {
    localStorage.removeItem("employee_app_auth");
    renderProtectedRoute("/");
    expect(screen.getByText("Login Page")).toBeInTheDocument();
  });

  it("shows warning when role is not allowed", () => {
    localStorage.setItem(
      "employee_app_auth",
      JSON.stringify({
        token: "token",
        role: "viewer",
        user: { email: "viewer@example.com" },
      })
    );
    renderProtectedRoute("/");
    expect(screen.getByText("You do not have permission to access this page.")).toBeInTheDocument();
  });
});
