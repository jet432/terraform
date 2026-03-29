import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  Stack,
  Switch,
  TextField,
} from "@mui/material";
import { useMemo, useState } from "react";

import type { Member } from "../../types";

interface MemberFormProps {
  open: boolean;
  initialValue?: Partial<Member>;
  defaultTeamId?: string;
  onClose: () => void;
  onSubmit: (payload: Omit<Member, "id" | "created_at" | "updated_at">) => Promise<void>;
}

function parseMetadata(raw: string): Record<string, string | number | boolean> {
  if (!raw.trim()) {
    return {};
  }
  const parsed = JSON.parse(raw);
  if (typeof parsed !== "object" || Array.isArray(parsed) || parsed === null) {
    throw new Error("Metadata JSON must be an object.");
  }
  return parsed;
}

export function MemberForm({ open, initialValue, defaultTeamId, onClose, onSubmit }: MemberFormProps) {
  const [name, setName] = useState(initialValue?.name ?? "");
  const [role, setRole] = useState(initialValue?.role ?? "");
  const [teamId, setTeamId] = useState(initialValue?.team_id ?? defaultTeamId ?? "");
  const [isLeader, setIsLeader] = useState(initialValue?.is_leader ?? false);
  const [isDirectStaff, setIsDirectStaff] = useState(initialValue?.is_direct_staff ?? true);
  const [reportsToMemberId, setReportsToMemberId] = useState(initialValue?.reports_to_member_id ?? "");
  const [metadata, setMetadata] = useState(JSON.stringify(initialValue?.metadata ?? {}, null, 2));
  const [error, setError] = useState<string | null>(null);

  const title = useMemo(() => (initialValue?.id ? "Edit Member" : "Create Member"), [initialValue?.id]);

  const handleSubmit = async () => {
    try {
      setError(null);
      await onSubmit({
        name,
        role,
        team_id: teamId,
        is_leader: isLeader,
        is_direct_staff: isDirectStaff,
        reports_to_member_id: reportsToMemberId || null,
        metadata: parseMetadata(metadata),
      });
      onClose();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} fullWidth>
      <DialogTitle>{title}</DialogTitle>
      <DialogContent>
        <Stack spacing={2} sx={{ mt: 1 }}>
          {error ? <Alert severity="error">{error}</Alert> : null}
          <TextField label="Name" value={name} onChange={(e) => setName(e.target.value)} fullWidth />
          <TextField label="Role" value={role} onChange={(e) => setRole(e.target.value)} fullWidth />
          <TextField label="Team ID" value={teamId} onChange={(e) => setTeamId(e.target.value)} fullWidth />
          <TextField
            label="Reports To Member ID"
            value={reportsToMemberId}
            onChange={(e) => setReportsToMemberId(e.target.value)}
            helperText="Optional"
            fullWidth
          />
          <FormControlLabel
            control={<Switch checked={isLeader} onChange={(e) => setIsLeader(e.target.checked)} />}
            label="Is Leader"
          />
          <FormControlLabel
            control={<Switch checked={isDirectStaff} onChange={(e) => setIsDirectStaff(e.target.checked)} />}
            label="Is Direct Staff"
          />
          <TextField
            label="Metadata JSON"
            value={metadata}
            onChange={(e) => setMetadata(e.target.value)}
            multiline
            minRows={4}
            fullWidth
          />
        </Stack>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button onClick={handleSubmit} variant="contained">
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}
