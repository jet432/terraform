import {
  Alert,
  Box,
  Card,
  CardContent,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";

import { useAuth } from "../hooks/useAuth";
import {
  fetchHighNonDirectRatio,
  fetchLeadersNonDirectStaff,
  fetchMonthlySummary,
  fetchNonColocatedLeaders,
  fetchReportingToOrgLeader,
} from "../services/analyticsService";
import type { AnalyticsResult, MonthlyAchievementSummary } from "../types";

interface DashboardData {
  nonColocated: AnalyticsResult;
  leadersNonDirectStaff: AnalyticsResult;
  highRatio: AnalyticsResult;
  reportingToOrgLeader: AnalyticsResult;
  monthlySummary: MonthlyAchievementSummary;
}

function StatCard({ title, value }: { title: string; value: number }) {
  return (
    <Card elevation={2}>
      <CardContent>
        <Typography variant="overline" color="text.secondary">
          {title}
        </Typography>
        <Typography variant="h4">{value}</Typography>
      </CardContent>
    </Card>
  );
}

export function DashboardPage() {
  const { token } = useAuth();
  const [month, setMonth] = useState("");
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    if (!token) {
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const [nonColocated, leadersNonDirectStaff, highRatio, reportingToOrgLeader, monthlySummary] =
        await Promise.all([
          fetchNonColocatedLeaders(token),
          fetchLeadersNonDirectStaff(token),
          fetchHighNonDirectRatio(token),
          fetchReportingToOrgLeader(token),
          fetchMonthlySummary(token, month || undefined),
        ]);

      setData({
        nonColocated,
        leadersNonDirectStaff,
        highRatio,
        reportingToOrgLeader,
        monthlySummary,
      });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [token]);

  return (
    <Stack spacing={3}>
      <Stack direction="row" justifyContent="space-between" alignItems="center">
        <Typography variant="h5">Analytics Dashboard</Typography>
        <TextField
          label="Month (YYYY-MM)"
          value={month}
          onChange={(event) => setMonth(event.target.value)}
          onBlur={() => void load()}
          size="small"
        />
      </Stack>

      {error ? <Alert severity="error">{error}</Alert> : null}
      {loading ? <CircularProgress /> : null}

      {!loading && data ? (
        <>
          <Box
            sx={{
              display: "grid",
              gridTemplateColumns: {
                xs: "1fr",
                sm: "repeat(2, minmax(0, 1fr))",
                md: "repeat(4, minmax(0, 1fr))",
              },
              gap: 2,
            }}
          >
            <Box>
              <StatCard title="Non-co-located leaders" value={data.nonColocated.count} />
            </Box>
            <Box>
              <StatCard title="Leaders non-direct staff" value={data.leadersNonDirectStaff.count} />
            </Box>
            <Box>
              <StatCard title="High non-direct ratio" value={data.highRatio.count} />
            </Box>
            <Box>
              <StatCard title="Reporting to org leader" value={data.reportingToOrgLeader.count} />
            </Box>
          </Box>

          <Card elevation={2}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Monthly Achievements Summary
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                Teams with achievements in selected month: {data.monthlySummary.count}
              </Typography>
              <List dense>
                {data.monthlySummary.summary.map((item) => (
                  <ListItem key={item.team_id} divider>
                    <ListItemText
                      primary={`Team ${item.team_id} (${item.total_achievements})`}
                      secondary={item.descriptions.join(" | ")}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </>
      ) : null}
    </Stack>
  );
}
