import { Alert, Box } from "@mui/material";
import { Navigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import type { Role } from "../types";

interface ProtectedRouteProps {
  children: React.ReactNode;
  roles?: Role[];
}

export function ProtectedRoute({ children, roles }: ProtectedRouteProps) {
  const { isAuthenticated, role } = useAuth();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (roles && role && !roles.includes(role)) {
    return (
      <Box sx={{ mt: 4 }}>
        <Alert severity="warning">You do not have permission to access this page.</Alert>
      </Box>
    );
  }

  return <>{children}</>;
}
