import React, { useEffect, useRef, useState } from "react";
import {
  Box,
  Typography,
  CircularProgress,
  List,
  ListItem,
  ListItemAvatar,
  Avatar,
} from "@mui/material";
import SmartToyIcon from "@mui/icons-material/SmartToy";
import { useMutation } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import { ChatBubble } from "./Agent/ChatBubble";
import { ChatInput } from "./Agent/ChatInput";
import type { GameState } from "../types/goldfish";
import type { ScryfallCard } from "../types/mtg";
import "../styles/AgentChat.css";

interface Message {
  role: "user" | "agent";
  content: string;
}

interface GoldfishRulesChatProps {
  // The selected node's snapshot - battlefield/hand (both players, when a
  // second deck is in the session) resolved to card names is what actually
  // frames the question. Null for a node with no state yet (e.g. bare root).
  state: GameState | null | undefined;
  cardById: Record<string, ScryfallCard>;
}

// Conversational rules chat embedded in a live practice session - unlike
// DeckPrimer's one-shot generation, this keeps message history like
// AgentChat, but auto-fills `context_cards` from the current board instead
// of asking the player to type card names in.
export const GoldfishRulesChat: React.FC<GoldfishRulesChatProps> = ({
  state,
  cardById,
}) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "agent",
      content:
        "Ask a rules question about the current board - I can see what's on the battlefield and in hand right now.",
    },
  ]);
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const mutation = useMutation({
    mutationFn: async (message: string) => {
      // Battlefield + hand (own and, for two-deck sessions, the opponent's)
      // - what's actually relevant to a rules question mid-game. Library/
      // graveyard/exile are left out; dedupe since the same card can appear
      // more than once across zones/copies.
      const ids = [
        ...(state?.battlefield ?? []),
        ...(state?.hand ?? []),
        ...(state?.opponent_zones?.battlefield ?? []),
        ...(state?.opponent_zones?.hand ?? []),
      ];
      const contextCards = Array.from(
        new Set(
          ids.map((id) => cardById[id]?.name).filter((n): n is string => !!n),
        ),
      );
      const res = await apiClient.post("/ai/chat", {
        message,
        context_cards: contextCards,
      });
      return res.data.response as string;
    },
    onSuccess: (data) => {
      setMessages((prev) => [...prev, { role: "agent", content: data }]);
    },
    onError: () => {
      setMessages((prev) => [
        ...prev,
        {
          role: "agent",
          content: "Sorry, I encountered an error. Please try again.",
        },
      ]);
    },
  });

  const handleSend = (message: string) => {
    setMessages((prev) => [...prev, { role: "user", content: message }]);
    mutation.mutate(message);
  };

  return (
    <Box sx={{ display: "flex", flexDirection: "column", height: "100%" }}>
      <Box sx={{ p: 2, borderBottom: 1, borderColor: "divider" }}>
        <Typography
          variant="subtitle1"
          fontWeight={700}
          sx={{ display: "flex", alignItems: "center", gap: 1 }}
        >
          <SmartToyIcon fontSize="small" /> Rules Judge
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Answers are framed around what's actually on the board.
        </Typography>
      </Box>

      <Box className="agent-chat-messages" sx={{ flex: 1 }}>
        <List>
          {messages.map((msg, index) => (
            <ChatBubble key={index} message={msg} />
          ))}
          {mutation.isPending && (
            <ListItem sx={{ display: "flex", gap: 1.5, alignItems: "center" }}>
              <ListItemAvatar sx={{ minWidth: 40, mt: 0 }}>
                <Avatar sx={{ bgcolor: "primary.main" }}>
                  <SmartToyIcon />
                </Avatar>
              </ListItemAvatar>
              <CircularProgress size={24} />
            </ListItem>
          )}
          <div ref={messagesEndRef} />
        </List>
      </Box>

      <ChatInput onSend={handleSend} disabled={mutation.isPending} />
    </Box>
  );
};
