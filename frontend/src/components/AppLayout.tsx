import { AppBar, Box, Button, Drawer, List, ListItemButton, ListItemText, Toolbar, Typography } from "@mui/material";
import { useMemo } from "react";
import { Link, useLocation } from "react-router-dom";
import { useMediaQuery } from "react-responsive";

import { useAuth } from "../hooks/useAuth";

const NAV_ITEMS = [
  { label: "Dashboard", path: "/" },
  { label: "Teams", path: "/teams" },
  { label: "Members", path: "/members" },
  { label: "Achievements", path: "/achievements" },
];

export function AppLayout({ children }: { children: React.ReactNode }) {
  const { pathname } = useLocation();
  const { user, logout } = useAuth();
  const isMobile = useMediaQuery({ maxWidth: 900 });

  const nav = useMemo(
    () => (
      <List>
        {NAV_ITEMS.map((item) => (
          <ListItemButton key={item.path} component={Link} to={item.path} selected={pathname === item.path}>
            <ListItemText primary={item.label} />
          </ListItemButton>
        ))}
      </List>
    ),
    [pathname]
  );

  return (
    <Box sx={{ minHeight: "100vh", background: "linear-gradient(180deg, #f5f8fb 0%, #eef4ea 100%)" }}>
      <AppBar position="static" color="inherit" elevation={1}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            ACME Team Management
          </Typography>
          <Typography variant="body2" sx={{ mr: 2 }}>
            {user?.email}
          </Typography>
          <Button onClick={logout} variant="outlined" size="small">
            Sign Out
          </Button>
        </Toolbar>
      </AppBar>
      <Box sx={{ display: "flex" }}>
        {isMobile ? (
          <Drawer variant="permanent" PaperProps={{ sx: { width: 88 } }}>
            <Toolbar />
            <Box sx={{ width: 88 }}>{nav}</Box>
          </Drawer>
        ) : (
          <Drawer variant="permanent" PaperProps={{ sx: { width: 240 } }}>
            <Toolbar />
            <Box sx={{ width: 240 }}>{nav}</Box>
          </Drawer>
        )}
        <Box component="main" sx={{ flexGrow: 1, p: 3, ml: isMobile ? "88px" : "240px" }}>
          {children}
        </Box>
      </Box>
    </Box>
  );
}
