import {
  Alert,
  Box,
  Button,
  CircularProgress,
  IconButton,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Tooltip,
  Typography,
} from "@mui/material";
import ContentCopyIcon from "@mui/icons-material/ContentCopy";
import { useEffect, useState } from "react";

import { TeamForm } from "../components/forms/TeamForm";
import { useAuth } from "../hooks/useAuth";
import { createTeam, deleteTeam, listTeams, updateTeam } from "../services/teamService";
import type { Team } from "../types";

function shortId(value: string): string {
  if (value.length <= 14) {
    return value;
  }
  return `${value.slice(0, 8)}...${value.slice(-6)}`;
}

export function TeamsPage() {
  const { token, role } = useAuth();
  const [teams, setTeams] = useState<Team[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Team | null>(null);

  const isAdmin = role === "admin";
  const canEdit = role === "admin" || role === "manager";

  const load = async () => {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await listTeams(token, { search: search || undefined, limit: 100 });
      setTeams(response.items);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [token]);

  const handleDelete = async (teamId: string) => {
    if (!token) {
      return;
    }
    try {
      await deleteTeam(token, teamId);
      await load();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleSubmit = async (payload: {
    name: string;
    location: string;
    leader_id: string | null;
    metadata: Record<string, string | number | boolean>;
  }) => {
    if (!token) {
      return;
    }

    if (editing) {
      await updateTeam(token, editing.id, payload);
    } else {
      await createTeam(token, payload);
    }

    setEditing(null);
    await load();
  };

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
        <Typography variant="h5">Teams</Typography>
        <Stack direction="row" spacing={1}>
          <TextField size="small" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search" />
          <Button variant="outlined" onClick={() => void load()}>
            Apply
          </Button>
          {isAdmin ? (
            <Button variant="contained" onClick={() => setFormOpen(true)}>
              New Team
            </Button>
          ) : null}
        </Stack>
      </Stack>

      <Alert severity="info" sx={{ mb: 2 }}>
        Use the Team ID column when creating members.
      </Alert>
      {error ? <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert> : null}
      {loading ? <CircularProgress /> : null}

      {!loading ? (
        <Paper>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Name</TableCell>
                <TableCell>Location</TableCell>
                <TableCell>Leader ID</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {teams.map((team) => (
                <TableRow key={team.id}>
                  <TableCell sx={{ width: 220 }}>
                    <Stack direction="row" spacing={0.5} alignItems="center">
                      <Tooltip title={team.id} arrow>
                        <Typography sx={{ fontFamily: "monospace", fontSize: 14 }}>{shortId(team.id)}</Typography>
                      </Tooltip>
                      <Tooltip title="Copy Team ID" arrow>
                        <IconButton size="small" onClick={() => navigator.clipboard.writeText(team.id)}>
                          <ContentCopyIcon fontSize="inherit" />
                        </IconButton>
                      </Tooltip>
                    </Stack>
                  </TableCell>
                  <TableCell>{team.name}</TableCell>
                  <TableCell>{team.location}</TableCell>
                  <TableCell>{team.leader_id ?? "-"}</TableCell>
                  <TableCell>
                    <Stack direction="row" spacing={1}>
                      {canEdit ? (
                        <Button
                          size="small"
                          onClick={() => {
                            setEditing(team);
                            setFormOpen(true);
                          }}
                        >
                          Edit
                        </Button>
                      ) : null}
                      {canEdit ? (
                        <Button size="small" color="error" onClick={() => void handleDelete(team.id)}>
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
        <TeamForm
          key={editing?.id ?? "new-team"}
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
