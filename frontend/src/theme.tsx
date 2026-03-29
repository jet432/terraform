import { CssBaseline, ThemeProvider, createTheme } from "@mui/material";

export const appTheme = createTheme({
  palette: {
    primary: { main: "#0E6BA8" },
    secondary: { main: "#6B8E23" },
    background: { default: "#F5F8FB", paper: "#FFFFFF" },
  },
  typography: {
    fontFamily: "Poppins, Nunito, Segoe UI, sans-serif",
    h4: { fontWeight: 700, letterSpacing: 0.2 },
    h5: { fontWeight: 700 },
  },
  shape: { borderRadius: 10 },
});

export function AppThemeProvider({ children }: { children: React.ReactNode }) {
  return (
    <ThemeProvider theme={appTheme}>
      <CssBaseline />
      {children}
    </ThemeProvider>
  );
}
