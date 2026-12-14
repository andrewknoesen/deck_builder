import React from "react";
import { Box, Button, CircularProgress, Paper, Typography } from "@mui/material";
import AutoStoriesIcon from "@mui/icons-material/AutoStories";
import RefreshIcon from "@mui/icons-material/Refresh";
import { useMutation } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown";
import { apiClient } from "../api/client";

interface DeckPrimerProps {
  deckId?: number;
}

// One-shot generation, not a conversation -- see DeckAdvisor.tsx for the chat
// shape this deliberately avoids. Each click is a fresh, uncached LLM call
// (the backend doesn't store the result), so "Regenerate" just re-fires it.
export const DeckPrimer: React.FC<DeckPrimerProps> = ({ deckId }) => {
  const mutation = useMutation({
    mutationFn: async () => {
      const res = await apiClient.post("/ai/primer", { deck_id: deckId });
      return res.data.response as string;
    },
  });

  if (!deckId) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="body2" color="text.secondary">
          Save this deck first (add a card to trigger auto-save) to generate a
          strategy primer.
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ display: "flex", flexDirection: "column", height: "100%", p: 2, gap: 2 }}>
      {!mutation.data && !mutation.isPending && (
        <Box
          sx={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 2,
            textAlign: "center",
          }}
        >
          <AutoStoriesIcon sx={{ fontSize: 40, color: "text.secondary" }} />
          <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 320 }}>
            Generate a strategy write-up for this deck: its game plan, key
            cards, and how to pilot it.
          </Typography>
          <Button variant="contained" onClick={() => mutation.mutate()}>
            Generate Primer
          </Button>
          {mutation.isError && (
            <Typography variant="body2" color="error">
              Couldn&apos;t generate a primer. Please try again.
            </Typography>
          )}
        </Box>
      )}

      {mutation.isPending && (
        <Box
          sx={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 2,
          }}
        >
          <CircularProgress size={28} />
          <Typography variant="body2" color="text.secondary">
            Writing the primer...
          </Typography>
        </Box>
      )}

      {mutation.data && !mutation.isPending && (
        <>
          <Button
            size="small"
            startIcon={<RefreshIcon />}
            onClick={() => mutation.mutate()}
            sx={{ alignSelf: "flex-start" }}
          >
            Regenerate
          </Button>
          <Box sx={{ flex: 1, overflowY: "auto" }}>
            <Paper variant="outlined" sx={{ p: 2 }}>
              <Box className="markdown-content">
                <ReactMarkdown>{mutation.data}</ReactMarkdown>
              </Box>
            </Paper>
          </Box>
        </>
      )}
    </Box>
  );
};
