import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";

import { AchievementForm } from "../components/forms/AchievementForm";
import { useAuth } from "../hooks/useAuth";
import {
  createAchievement,
  deleteAchievement,
  listAchievements,
  updateAchievement,
} from "../services/achievementService";
import type { Achievement } from "../types";

export function AchievementsPage() {
  const { token, role } = useAuth();
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Achievement | null>(null);

  const canWrite = role === "admin" || role === "manager";

  const load = async () => {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await listAchievements(token, { search: search || undefined, limit: 100 });
      setAchievements(response.items);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [token]);

  const handleDelete = async (achievementId: string) => {
    if (!token) {
      return;
    }
    try {
      await deleteAchievement(token, achievementId);
      await load();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleSubmit = async (payload: Omit<Achievement, "id" | "created_at" | "updated_at">) => {
    if (!token) {
      return;
    }
    if (editing) {
      await updateAchievement(token, editing.id, payload);
    } else {
      await createAchievement(token, payload);
    }
    setEditing(null);
    await load();
  };

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
        <Typography variant="h5">Achievements</Typography>
        <Stack direction="row" spacing={1}>
          <TextField size="small" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search" />
          <Button variant="outlined" onClick={() => void load()}>
            Apply
          </Button>
          {canWrite ? (
            <Button variant="contained" onClick={() => setFormOpen(true)}>
              New Achievement
            </Button>
          ) : null}
        </Stack>
      </Stack>

      {error ? <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert> : null}
      {loading ? <CircularProgress /> : null}

      {!loading ? (
        <Paper>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Month</TableCell>
                <TableCell>Team ID</TableCell>
                <TableCell>Description</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {achievements.map((achievement) => (
                <TableRow key={achievement.id}>
                  <TableCell>{achievement.month}</TableCell>
                  <TableCell>{achievement.team_id}</TableCell>
                  <TableCell>{achievement.description}</TableCell>
                  <TableCell>
                    <Stack direction="row" spacing={1}>
                      {canWrite ? (
                        <Button
                          size="small"
                          onClick={() => {
                            setEditing(achievement);
                            setFormOpen(true);
                          }}
                        >
                          Edit
                        </Button>
                      ) : null}
                      {canWrite ? (
                        <Button size="small" color="error" onClick={() => void handleDelete(achievement.id)}>
                          Delete
                        </Button>
                      ) : null}
                    </Stack>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Paper>
      ) : null}

      {formOpen ? (
        <AchievementForm
          key={editing?.id ?? "new-achievement"}
          open={formOpen}
          initialValue={editing ?? undefined}
          onClose={() => {
            setFormOpen(false);
            setEditing(null);
          }}
          onSubmit={handleSubmit}
        />
      ) : null}
    </Box>
  );
}
