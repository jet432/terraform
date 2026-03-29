import { Alert, Button, Dialog, DialogActions, DialogContent, DialogTitle, Stack, TextField } from "@mui/material";
import { useMemo, useState } from "react";

import type { Team } from "../../types";

interface TeamFormProps {
  open: boolean;
  initialValue?: Partial<Team>;
  onClose: () => void;
  onSubmit: (payload: {
    name: string;
    location: string;
    leader_id: string | null;
    metadata: Record<string, string | number | boolean>;
  }) => Promise<void>;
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

export function TeamForm({ open, initialValue, onClose, onSubmit }: TeamFormProps) {
  const [name, setName] = useState(initialValue?.name ?? "");
  const [location, setLocation] = useState(initialValue?.location ?? "");
  const [leaderId, setLeaderId] = useState(initialValue?.leader_id ?? "");
  const [metadata, setMetadata] = useState(JSON.stringify(initialValue?.metadata ?? {}, null, 2));
  const [error, setError] = useState<string | null>(null);

  const title = useMemo(() => (initialValue?.id ? "Edit Team" : "Create Team"), [initialValue?.id]);

  const handleSubmit = async () => {
    try {
      setError(null);
      await onSubmit({
        name,
        location,
        leader_id: leaderId || null,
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
          <TextField label="Team Name" value={name} onChange={(e) => setName(e.target.value)} fullWidth />
          <TextField label="Location" value={location} onChange={(e) => setLocation(e.target.value)} fullWidth />
          <TextField
            label="Leader ID"
            value={leaderId}
            onChange={(e) => setLeaderId(e.target.value)}
            helperText="Optional"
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
