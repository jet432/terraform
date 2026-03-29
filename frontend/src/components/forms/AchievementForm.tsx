import { Alert, Button, Dialog, DialogActions, DialogContent, DialogTitle, Stack, TextField } from "@mui/material";
import { useMemo, useState } from "react";

import type { Achievement } from "../../types";

interface AchievementFormProps {
  open: boolean;
  initialValue?: Partial<Achievement>;
  defaultTeamId?: string;
  onClose: () => void;
  onSubmit: (payload: Omit<Achievement, "id" | "created_at" | "updated_at">) => Promise<void>;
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

export function AchievementForm({ open, initialValue, defaultTeamId, onClose, onSubmit }: AchievementFormProps) {
  const [teamId, setTeamId] = useState(initialValue?.team_id ?? defaultTeamId ?? "");
  const [month, setMonth] = useState(initialValue?.month ?? "");
  const [description, setDescription] = useState(initialValue?.description ?? "");
  const [metadata, setMetadata] = useState(JSON.stringify(initialValue?.metadata ?? {}, null, 2));
  const [error, setError] = useState<string | null>(null);

  const title = useMemo(
    () => (initialValue?.id ? "Edit Achievement" : "Create Achievement"),
    [initialValue?.id]
  );

  const handleSubmit = async () => {
    try {
      setError(null);
      await onSubmit({
        team_id: teamId,
        month,
        description,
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
          <TextField label="Team ID" value={teamId} onChange={(e) => setTeamId(e.target.value)} fullWidth />
          <TextField
            label="Month"
            value={month}
            onChange={(e) => setMonth(e.target.value)}
            helperText="Format: YYYY-MM"
            fullWidth
          />
          <TextField
            label="Description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            multiline
            minRows={3}
            fullWidth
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
