import React from 'react';
import {
  Card,
  CardMedia,
  Box,
  Typography,
  IconButton,
  Menu,
  MenuItem,
  Tooltip,
} from "@mui/material";
import RemoveIcon from "@mui/icons-material/Remove";
import AddIcon from "@mui/icons-material/Add";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import DeleteIcon from "@mui/icons-material/Delete";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import CategoryIcon from "@mui/icons-material/Category";
import Chip from "@mui/material/Chip";
import type { DeckCard as DeckCardType } from "../types/mtg";

import { useCardHover } from "../context/useCardHover";
import { useCategories } from "../hooks/useCategories";
import { displayPrice, tcgplayerSearchUrl } from "../utils/price";

// Tag chips are compact and read-only -- open-ended LLM-classified themes,
// not a fixed taxonomy like category, so no click-to-edit menu. Cap how many
// render inline so a heavily-tagged card can't blow out the overlay layout.
const MAX_VISIBLE_TAGS = 3;

interface DeckCardProps {
  deckCard: DeckCardType;
  onUpdateQuantity: (cardId: string, delta: number) => void;
  onRemove: (cardId: string) => void;
  onMoveCard?: (cardId: string, fromBoard: string, toBoard: string, quantity?: number) => void;
  onSetCategory?: (cardId: string, board: string, category: string) => void;
  onFindSynergies?: (deckCard: DeckCardType) => void;
  isCommanderFormat?: boolean;
  limit?: number;
  isIllegal?: boolean;
  canBeCommander?: boolean;
  currentTotalQuantity?: number;
}

export const DeckCard = React.memo<DeckCardProps>(
  ({
    deckCard,
    onUpdateQuantity,
    onRemove,
    onMoveCard,
    onSetCategory,
    onFindSynergies,
    isCommanderFormat,
    limit = 4,
    isIllegal = false,
    canBeCommander = true,
    currentTotalQuantity,
  }) => {
    const isOverLimit = (currentTotalQuantity ?? deckCard.quantity) > limit;
    const { setHoveredCard } = useCardHover();
    const { data: categories = [] } = useCategories();

    // Menu State
    const [anchorEl, setAnchorEl] = React.useState<null | HTMLElement>(null);
    const openMenu = Boolean(anchorEl);

    const handleMenuClick = (event: React.MouseEvent<HTMLElement>) => {
      event.stopPropagation();
      setAnchorEl(event.currentTarget);
    };

    const handleMenuClose = (e?: React.MouseEvent) => {
      if (e) e.stopPropagation();
      setAnchorEl(null);
    };

    const handleMove = (targetBoard: string, quantity: number = 1) => {
      if (onMoveCard) {
        onMoveCard(deckCard.card_id, deckCard.board, targetBoard, quantity);
      }
      handleMenuClose();
    };

    const handleMoveAll = (targetBoard: string) => {
        handleMove(targetBoard, deckCard.quantity);
    };

    // Category Menu State
    const [catAnchorEl, setCatAnchorEl] = React.useState<null | HTMLElement>(null);
    const openCatMenu = Boolean(catAnchorEl);

    const handleCatMenuClick = (event: React.MouseEvent<HTMLElement>) => {
      event.stopPropagation();
      setCatAnchorEl(event.currentTarget);
    };

    const handleCatMenuClose = (e?: React.MouseEvent) => {
      if (e) e.stopPropagation();
      setCatAnchorEl(null);
    };

    const handleSetCategory = (category: string) => {
      onSetCategory?.(deckCard.card_id, deckCard.board, category);
      handleCatMenuClose();
    };

    return (
      <Box
        sx={{ position: "relative", width: "100%", aspectRatio: "2.5/3.5" }}
        onMouseEnter={() => deckCard.card && setHoveredCard(deckCard.card)}
        onMouseLeave={() => setHoveredCard(null)}
      >
        {/* Illegality Badge */}
        {isIllegal && (
          <Box
            sx={{
              position: "absolute",
              top: 8,
              left: 8,
              zIndex: 20,
              bgcolor: "error.main",
              color: "white",
              px: 1,
              py: 0.5,
              borderRadius: 1,
              fontSize: "0.6rem",
              fontWeight: 900,
              boxShadow: 4,
              pointerEvents: "none",
            }}
          >
            ILLEGAL
          </Box>
        )}
        {/* Quantity Badge (Always Visible initially, hidden on hover via CSS) */}
        <Box
          sx={{
            position: "absolute",
            top: -8,
            right: -8,
            width: 28,
            height: 28,
            bgcolor:
              isOverLimit || isIllegal ? "error.main" : "background.paper",
            color: isOverLimit || isIllegal ? "white" : "text.primary",
            border: 1,
            borderColor: isOverLimit || isIllegal ? "error.main" : "divider",
            borderRadius: "50%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            zIndex: 20,
            boxShadow: 4,
            fontWeight: 900,
            fontSize: "0.75rem",
            transition: "opacity 0.2s",
            opacity: 1,
            ".parent-card:hover &": { opacity: 0 }, // Hide when hovering the card controller
          }}
        >
          x{deckCard.quantity}
        </Box>

        <Card
          className="parent-card"
          sx={{
            width: "100%",
            height: "100%",
            position: "relative",
            borderRadius: 0,
            border: 1,
            borderColor:
              isOverLimit || isIllegal
                ? "error.main"
                : deckCard.board === "commander"
                  ? "warning.main"
                  : "divider",
            borderWidth:
              isOverLimit || isIllegal || deckCard.board === "commander"
                ? 2
                : 1,
            overflow: "visible", // For scale effect
            "&:hover": { zIndex: 10 },
          }}
        >
          <Box
            sx={{
              position: "relative",
              width: "100%",
              height: "100%",
              borderRadius: 0,
              overflow: "hidden",
              transition: "transform 0.3s cubic-bezier(0.4, 0, 0.2, 1)",
              "&:hover": { transform: "scale(1.05)", boxShadow: 12 },
              filter: isIllegal ? "grayscale(100%)" : "none",
            }}
          >
            {deckCard.card?.image_uris?.normal ? (
              <CardMedia
                component="img"
                image={deckCard.card.image_uris.normal}
                alt={deckCard.card.name}
                loading="lazy"
                sx={{ width: "100%", height: "100%", objectFit: "cover" }}
              />
            ) : (
              <Box
                sx={{
                  width: "100%",
                  height: "100%",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  bgcolor: "background.paper",
                  p: 2,
                  textAlign: "center",
                }}
              >
                <Typography
                  variant="body2"
                  color="text.secondary"
                  fontWeight="700"
                >
                  {deckCard.card?.name}
                </Typography>
              </Box>
            )}

            {/* Overlay */}
            <Box
              sx={{
                position: "absolute",
                inset: 0,
                bgcolor: "rgba(0,0,0,0.7)",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                gap: 1.5,
                opacity: 0,
                transition: "opacity 0.2s",
                "&:hover": { opacity: 1 },
              }}
            >
              <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                <IconButton
                  size="small"
                  onClick={(e) => {
                    e.stopPropagation();
                    onUpdateQuantity(deckCard.card_id, -1);
                  }}
                  sx={{
                    bgcolor: "background.paper",
                    "&:hover": { bgcolor: "secondary.main", color: "white" },
                  }}
                >
                  <RemoveIcon fontSize="small" />
                </IconButton>
                <Typography
                  variant="h6"
                  fontWeight="900"
                  sx={{ minWidth: 24, textAlign: "center" }}
                >
                  {deckCard.quantity}
                </Typography>
                <IconButton
                  size="small"
                  onClick={(e) => {
                    e.stopPropagation();
                    onUpdateQuantity(deckCard.card_id, 1);
                  }}
                  sx={{
                    bgcolor: "background.paper",
                    "&:hover": { bgcolor: "#5f9e78", color: "white" },
                  }} // Emerald-500 equivalent
                >
                  <AddIcon fontSize="small" />
                </IconButton>
              </Box>

              {/* Price + Buy Link */}
              <Box sx={{ display: "flex", alignItems: "center", gap: 0.75 }}>
                <Typography variant="caption" fontWeight="700" color="text.secondary">
                  {displayPrice(deckCard.card?.prices) ?? "—"}
                </Typography>
                {deckCard.card && (
                  <Tooltip title="Buy on TCGplayer">
                    <IconButton
                      size="small"
                      component="a"
                      href={tcgplayerSearchUrl(deckCard.card.name)}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      sx={{
                        bgcolor: "background.paper",
                        color: "text.secondary",
                        "&:hover": { bgcolor: "primary.main", color: "white" },
                      }}
                    >
                      <OpenInNewIcon fontSize="inherit" sx={{ fontSize: "0.9rem" }} />
                    </IconButton>
                  </Tooltip>
                )}
              </Box>

              {/* Tag chips -- read-only, no override menu (open-ended
                  LLM-classified themes, not a fixed picker like category).
                  Wraps up to MAX_VISIBLE_TAGS chips + a "+N" overflow chip so
                  a heavily-tagged card can't blow out the card's layout. */}
              {deckCard.tags.length > 0 && (
                <Box
                  sx={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "center",
                    gap: 0.5,
                    px: 1,
                    maxWidth: "100%",
                  }}
                >
                  {deckCard.tags.slice(0, MAX_VISIBLE_TAGS).map((tag) => (
                    <Chip
                      key={tag}
                      label={tag}
                      size="small"
                      sx={{
                        height: 18,
                        fontSize: "0.6rem",
                        fontWeight: 700,
                        bgcolor: "action.hover",
                        color: "text.secondary",
                      }}
                    />
                  ))}
                  {deckCard.tags.length > MAX_VISIBLE_TAGS && (
                    <Chip
                      label={`+${deckCard.tags.length - MAX_VISIBLE_TAGS}`}
                      size="small"
                      sx={{
                        height: 18,
                        fontSize: "0.6rem",
                        fontWeight: 700,
                        bgcolor: "action.hover",
                        color: "text.secondary",
                      }}
                    />
                  )}
                </Box>
              )}

              {/* Actions Row */}
              <Box sx={{ display: "flex", gap: 1, mt: 1 }}>
                {/* Board Menu */}
                {onMoveCard && (
                  <>
                    <IconButton
                      size="small"
                      onClick={handleMenuClick}
                      sx={{
                        bgcolor: "background.paper",
                        color: "text.secondary",
                        "&:hover": { bgcolor: "primary.main", color: "white" },
                      }}
                    >
                      <MoreVertIcon fontSize="small" />
                    </IconButton>
                    <Menu
                      anchorEl={anchorEl}
                      open={openMenu}
                      onClose={() => handleMenuClose()}
                      anchorOrigin={{
                        vertical: "bottom",
                        horizontal: "center",
                      }}
                      transformOrigin={{
                        vertical: "top",
                        horizontal: "center",
                      }}
                      PaperProps={{ sx: { minWidth: 160 } }}
                    >
                      {deckCard.board !== "main" && (
                        deckCard.quantity > 1 ? [
                            <MenuItem key="move-one-main" onClick={() => handleMove("main", 1)}>
                                Move One to Main
                            </MenuItem>,
                            <MenuItem key="move-all-main" onClick={() => handleMoveAll("main")}>
                                Move All to Main
                            </MenuItem>
                        ] : (
                            <MenuItem onClick={() => handleMove("main")}>
                                Move to Mainboard
                            </MenuItem>
                        )
                      )}
                      {deckCard.board !== "side" && (
                        deckCard.quantity > 1 ? [
                            <MenuItem key="move-one-side" onClick={() => handleMove("side", 1)}>
                                Move One to Side
                            </MenuItem>,
                            <MenuItem key="move-all-side" onClick={() => handleMoveAll("side")}>
                                Move All to Side
                            </MenuItem>
                        ] : (
                            <MenuItem onClick={() => handleMove("side")}>
                                Move to Sideboard
                            </MenuItem>
                        )
                      )}
                      {deckCard.board !== "maybe" && (
                         deckCard.quantity > 1 ? [
                            <MenuItem key="move-one-maybe" onClick={() => handleMove("maybe", 1)}>
                                Move One to Maybe
                            </MenuItem>,
                            <MenuItem key="move-all-maybe" onClick={() => handleMoveAll("maybe")}>
                                Move All to Maybe
                            </MenuItem>
                         ] : (
                            <MenuItem onClick={() => handleMove("maybe")}>
                                Move to Maybeboard
                            </MenuItem>
                         )
                      )}
                      {isCommanderFormat &&
                        canBeCommander &&
                        deckCard.board !== "commander" && (
                          <MenuItem onClick={() => handleMove("commander", 1)}>
                            Set as Commander
                          </MenuItem>
                        )}
                    </Menu>
                  </>
                )}

                {/* Category Menu */}
                {onSetCategory && (
                  <>
                    <Tooltip title="Set category">
                      <IconButton
                        size="small"
                        onClick={handleCatMenuClick}
                        sx={{
                          bgcolor: "background.paper",
                          color: "text.secondary",
                          "&:hover": { bgcolor: "primary.main", color: "white" },
                        }}
                      >
                        <CategoryIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    <Menu
                      anchorEl={catAnchorEl}
                      open={openCatMenu}
                      onClose={() => handleCatMenuClose()}
                      anchorOrigin={{
                        vertical: "bottom",
                        horizontal: "center",
                      }}
                      transformOrigin={{
                        vertical: "top",
                        horizontal: "center",
                      }}
                      PaperProps={{ sx: { minWidth: 160 } }}
                    >
                      {categories.map((category) => (
                        <MenuItem
                          key={category.name}
                          selected={deckCard.category === category.name}
                          onClick={() => handleSetCategory(category.name)}
                        >
                          {category.name}
                        </MenuItem>
                      ))}
                    </Menu>
                  </>
                )}

                {onFindSynergies && deckCard.card && (
                  <Tooltip title="Find synergies">
                    <IconButton
                      size="small"
                      onClick={(e) => {
                        e.stopPropagation();
                        onFindSynergies(deckCard);
                      }}
                      sx={{
                        bgcolor: "background.paper",
                        color: "text.secondary",
                        "&:hover": { bgcolor: "primary.main", color: "white" },
                      }}
                    >
                      <AutoAwesomeIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                )}

                <IconButton
                  size="small"
                  onClick={(e) => {
                    e.stopPropagation();
                    onRemove(deckCard.card_id);
                  }}
                  sx={{
                    bgcolor: "background.paper",
                    color: "error.main",
                    "&:hover": { bgcolor: "error.main", color: "white" },
                  }}
                >
                  <DeleteIcon fontSize="small" />
                </IconButton>
              </Box>
            </Box>
          </Box>
        </Card>
      </Box>
    );
  }
);
