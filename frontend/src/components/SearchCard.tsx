import React from 'react';
import { Card, CardMedia, Box, Typography, IconButton, Tooltip } from '@mui/material';
import { alpha } from '@mui/material/styles';
import AddCircleIcon from '@mui/icons-material/AddCircle';
import OpenInNewIcon from '@mui/icons-material/OpenInNew';
import type { ScryfallCard } from '../types/mtg';

import { useCardHover } from "../context/useCardHover";
import { displayPrice, tcgplayerSearchUrl } from "../utils/price";

interface SearchCardProps {
    card: ScryfallCard;
    onAdd: (card: ScryfallCard) => void;
}

export const SearchCard = React.memo<SearchCardProps>(({ card, onAdd }) => {
    const { setHoveredCard } = useCardHover();

    return (
      <Card
        sx={{
          height: "100%",
          display: "flex",
          flexDirection: "column",
          borderRadius: 0,
          bgcolor: "transparent",
          boxShadow: "none",
          "&:hover": {
            "& .image-wrapper": {
              transform: "translateY(-8px)",
              boxShadow: 12,
            },
            "& .card-name": { color: "primary.main" },
          },
        }}
      >
        <Box
          className="image-wrapper"
          sx={{
            position: "relative",
            borderRadius: 0,
            overflow: "hidden",
            aspectRatio: "2.5/3.5",
            boxShadow: 4,
            transition: "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)",
            mb: 1.5,
            cursor: "pointer",
            bgcolor: "background.paper",
          }}
          onClick={() => onAdd(card)}
          onMouseEnter={() => setHoveredCard(card)}
          onMouseLeave={() => setHoveredCard(null)}
        >
          {card.image_uris?.normal ? (
            <CardMedia
              component="img"
              image={card.image_uris.normal}
              alt={card.name}
              loading="lazy"
              sx={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          ) : (
            <Box
              sx={{
                width: "100%",
                height: "100%",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                p: 2,
                textAlign: "center",
              }}
            >
              <Typography
                variant="caption"
                color="text.secondary"
                fontWeight="900"
                textTransform="uppercase"
                letterSpacing={1}
                mb={1}
              >
                No Image
              </Typography>
              <Typography
                variant="body2"
                color="text.secondary"
                fontWeight="700"
              >
                {card.name}
              </Typography>
            </Box>
          )}

          {/* Hover Add Overlay */}
          <Box
            sx={{
              position: "absolute",
              inset: 0,
              // Theme primary at 40% alpha, resolved from the live palette
              // instead of a hardcoded hex, so this doesn't silently drift
              // back to a retired accent color the next time the palette
              // changes (this literal used to be the old gold accent).
              bgcolor: (theme) => alpha(theme.palette.primary.main, 0.4),
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              opacity: 0,
              transition: "opacity 0.2s",
              "&:hover": { opacity: 1 },
            }}
          >
            <Box
              sx={{
                bgcolor: "background.paper",
                borderRadius: "50%",
                p: 1,
                display: "flex",
                boxShadow: 4,
              }}
            >
              <AddCircleIcon color="primary" sx={{ fontSize: 32 }} />
            </Box>
          </Box>
        </Box>

        <Box sx={{ px: 0.5 }}>
          <Typography
            className="card-name"
            variant="subtitle2"
            fontWeight="700"
            noWrap
            sx={{ transition: "color 0.2s" }}
          >
            {card.name}
          </Typography>
          <Typography
            variant="caption"
            fontWeight="700"
            color="text.secondary"
            sx={{ textTransform: "uppercase", letterSpacing: 0.5 }}
          >
            {card.type_line?.split(" — ")[0]}
          </Typography>
          <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mt: 0.25 }}>
            <Typography variant="caption" fontWeight="700" color="text.secondary">
              {displayPrice(card.prices) ?? "—"}
            </Typography>
            <Tooltip title="Buy on TCGplayer">
              <IconButton
                size="small"
                component="a"
                href={tcgplayerSearchUrl(card.name)}
                target="_blank"
                rel="noopener noreferrer"
                onClick={(e) => e.stopPropagation()}
                sx={{ p: 0.25, color: "text.secondary", "&:hover": { color: "primary.main" } }}
              >
                <OpenInNewIcon sx={{ fontSize: "0.9rem" }} />
              </IconButton>
            </Tooltip>
          </Box>
        </Box>
      </Card>
    );
});
