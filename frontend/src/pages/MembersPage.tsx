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

import { MemberForm } from "../components/forms/MemberForm";
import { useAuth } from "../hooks/useAuth";
import { createMember, deleteMember, listMembers, updateMember } from "../services/memberService";
import type { Member } from "../types";

function shortId(value: string): string {
  if (value.length <= 14) {
    return value;
  }
  return `${value.slice(0, 8)}...${value.slice(-6)}`;
}

export function MembersPage() {
  const { token, role } = useAuth();
  const [members, setMembers] = useState<Member[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Member | null>(null);

  const canWrite = role === "admin" || role === "manager";

  const load = async () => {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await listMembers(token, { search: search || undefined, limit: 100 });
      setMembers(response.items);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [token]);

  const handleDelete = async (memberId: string) => {
    if (!token) {
      return;
    }
    try {
      await deleteMember(token, memberId);
      await load();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleSubmit = async (payload: Omit<Member, "id" | "created_at" | "updated_at">) => {
    if (!token) {
      return;
    }

    if (editing) {
      await updateMember(token, editing.id, payload);
    } else {
      await createMember(token, payload);
    }
    setEditing(null);
    await load();
  };

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
        <Typography variant="h5">Members</Typography>
        <Stack direction="row" spacing={1}>
          <TextField size="small" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search" />
          <Button variant="outlined" onClick={() => void load()}>
            Apply
          </Button>
          {canWrite ? (
            <Button variant="contained" onClick={() => setFormOpen(true)}>
              New Member
            </Button>
          ) : null}
        </Stack>
      </Stack>

      <Alert severity="info" sx={{ mb: 2 }}>
        Use Member IDs for Team Leader ID and Reports To Member ID fields.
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
                <TableCell>Role</TableCell>
                <TableCell>Team ID</TableCell>
                <TableCell>Leader</TableCell>
                <TableCell>Direct Staff</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {members.map((member) => (
                <TableRow key={member.id}>
                  <TableCell sx={{ width: 220 }}>
                    <Stack direction="row" spacing={0.5} alignItems="center">
                      <Tooltip title={member.id} arrow>
                        <Typography sx={{ fontFamily: "monospace", fontSize: 14 }}>{shortId(member.id)}</Typography>
                      </Tooltip>
                      <Tooltip title="Copy Member ID" arrow>
                        <IconButton size="small" onClick={() => navigator.clipboard.writeText(member.id)}>
                          <ContentCopyIcon fontSize="inherit" />
                        </IconButton>
                      </Tooltip>
                    </Stack>
                  </TableCell>
                  <TableCell>{member.name}</TableCell>
                  <TableCell>{member.role}</TableCell>
                  <TableCell>{member.team_id}</TableCell>
                  <TableCell>{member.is_leader ? "Yes" : "No"}</TableCell>
                  <TableCell>{member.is_direct_staff ? "Yes" : "No"}</TableCell>
                  <TableCell>
                    <Stack direction="row" spacing={1}>
                      {canWrite ? (
                        <Button
                          size="small"
                          onClick={() => {
                            setEditing(member);
                            setFormOpen(true);
                          }}
                        >
                          Edit
                        </Button>
                      ) : null}
                      {canWrite ? (
                        <Button size="small" color="error" onClick={() => void handleDelete(member.id)}>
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
        <MemberForm
          key={editing?.id ?? "new-member"}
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
