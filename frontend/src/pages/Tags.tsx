import React, { useMemo, useState } from "react";
import {
  Container,
  Box,
  Typography,
  Autocomplete,
  TextField,
  CircularProgress,
  Grid,
  Card,
  CardMedia,
  InputAdornment,
  createFilterOptions,
} from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import LocalOfferIcon from "@mui/icons-material/LocalOffer";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { ScryfallCard, Tag } from "../types/mtg";
import { useCardHover } from "../context/useCardHover";
import "../styles/DeckList.css";

// Cards returned by GET /tags/{name}/cards are ScryfallCard plus a distance
// (ascending = closer match), see backend app/schemas/tags.py TagCardPublic.
interface TagCard extends ScryfallCard {
  distance: number;
}

// The freeSolo "propose a new tag" option, distinguished from a real Tag by
// `isNew` -- same pattern as MUI's "filter + creatable option" recipe.
interface TagOption extends Tag {
  isNew?: boolean;
}

const filter = createFilterOptions<TagOption>();

// Minimal read-only card tile for browsing a tag's matches -- no add/remove,
// unlike SearchCard/CollectionCardComponent which are tied to a mutation.
const TagCardTile: React.FC<{ card: TagCard }> = ({ card }) => {
  const { setHoveredCard } = useCardHover();
  return (
    <Box
      sx={{ position: "relative", width: "100%", aspectRatio: "2.5/3.5", cursor: "default" }}
      onMouseEnter={() => setHoveredCard(card)}
      onMouseLeave={() => setHoveredCard(null)}
    >
      <Card
        sx={{
          width: "100%",
          height: "100%",
          borderRadius: 0,
          border: 1,
          borderColor: "divider",
          overflow: "hidden",
          transition: "transform 0.2s",
          "&:hover": { transform: "scale(1.05)", boxShadow: 12, zIndex: 10 },
        }}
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
              alignItems: "center",
              justifyContent: "center",
              bgcolor: "background.paper",
              p: 2,
              textAlign: "center",
            }}
          >
            <Typography variant="body2" color="text.secondary" fontWeight="700">
              {card.name}
            </Typography>
          </Box>
        )}
      </Card>
    </Box>
  );
};

export const Tags: React.FC = () => {
  const queryClient = useQueryClient();
  const [selectedTag, setSelectedTag] = useState<Tag | null>(null);
  const [inputValue, setInputValue] = useState("");

  const { data: tags = [], isLoading: tagsLoading } = useQuery<Tag[]>({
    queryKey: ["tags"],
    queryFn: async () => {
      const res = await apiClient.get("/tags/");
      return res.data;
    },
  });

  const { data: tagCards, isLoading: cardsLoading } = useQuery<TagCard[]>({
    queryKey: ["tag-cards", selectedTag?.name],
    queryFn: async () => {
      const res = await apiClient.get(`/tags/${encodeURIComponent(selectedTag!.name)}/cards`);
      return res.data;
    },
    enabled: !!selectedTag,
  });

  const proposeMutation = useMutation({
    mutationFn: async (name: string) => {
      const res = await apiClient.post("/tags/propose", { name });
      return res.data as Tag & { matched_card_count: number };
    },
    onSuccess: (tag) => {
      queryClient.invalidateQueries({ queryKey: ["tags"] });
      setSelectedTag({ name: tag.name, description: tag.description });
      setInputValue(tag.name);
    },
  });

  const options: TagOption[] = useMemo(() => tags, [tags]);

  return (
    <Container maxWidth="xl" className="deck-list-container">
      <Box className="deck-list-header">
        <Box>
          <Typography
            variant="h3"
            component="h1"
            fontWeight="900"
            gutterBottom
            className="deck-list-title"
          >
            <LocalOfferIcon sx={{ fontSize: 40, color: "primary.main" }} /> Tags
          </Typography>
          <Typography variant="subtitle1" color="text.secondary" fontWeight="500">
            Browse thematic archetypes, or propose a new one.
          </Typography>
        </Box>
      </Box>

      <Autocomplete<TagOption, false, false, true>
        freeSolo
        loading={tagsLoading}
        options={options}
        value={selectedTag}
        inputValue={inputValue}
        onInputChange={(_, newValue) => setInputValue(newValue)}
        isOptionEqualToValue={(option, value) => option.name === value.name}
        getOptionLabel={(option) => (typeof option === "string" ? option : option.name)}
        filterOptions={(opts, params) => {
          const filtered = filter(opts, params);
          const exists = opts.some(
            (o) => o.name.toLowerCase() === params.inputValue.toLowerCase(),
          );
          if (params.inputValue !== "" && !exists) {
            filtered.push({ name: params.inputValue, description: "", isNew: true });
          }
          return filtered;
        }}
        onChange={(_, value) => {
          if (!value || typeof value === "string") return;
          if (value.isNew) {
            proposeMutation.mutate(value.name);
          } else {
            setSelectedTag(value);
          }
        }}
        renderOption={(props, option) => {
          const { key, ...rest } = props;
          return (
            <Box component="li" key={key} {...rest}>
              {option.isNew ? `Propose tag: "${option.name}"` : option.name}
            </Box>
          );
        }}
        renderInput={(params) => (
          <TextField
            {...params}
            placeholder="Search tags, or type a new one to propose it..."
            fullWidth
            variant="outlined"
            sx={{ mb: 4 }}
            InputProps={{
              ...params.InputProps,
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon color="action" />
                </InputAdornment>
              ),
              endAdornment: (
                <>
                  {tagsLoading ? <CircularProgress color="inherit" size={20} /> : null}
                  {params.InputProps.endAdornment}
                </>
              ),
            }}
          />
        )}
      />

      {proposeMutation.isPending && (
        <Box sx={{ display: "flex", alignItems: "center", gap: 2, py: 4 }}>
          <CircularProgress size={24} />
          <Typography color="text.secondary">
            Generating "{proposeMutation.variables}" — classifying cards against it, this
            takes a few seconds...
          </Typography>
        </Box>
      )}

      {proposeMutation.isError && (
        <Typography color="error" sx={{ py: 2 }}>
          Failed to propose that tag. Try again.
        </Typography>
      )}

      {!proposeMutation.isPending && selectedTag && (
        <Box>
          <Typography variant="h5" fontWeight="800">
            {selectedTag.name}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 3, maxWidth: 800 }}>
            {selectedTag.description}
          </Typography>

          {cardsLoading ? (
            <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
              <CircularProgress />
            </Box>
          ) : tagCards && tagCards.length > 0 ? (
            <Grid container spacing={2}>
              {tagCards.map((card) => (
                <Grid size={{ xs: 3, sm: 2, lg: 1.5 }} key={card.id}>
                  <TagCardTile card={card} />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Typography color="text.secondary">No matching cards yet.</Typography>
          )}
        </Box>
      )}

      {!proposeMutation.isPending && !selectedTag && (
        <Box className="deck-list-empty">
          <Box className="deck-list-empty-icon">
            <LocalOfferIcon sx={{ fontSize: 40, color: "text.secondary" }} />
          </Box>
          <Typography variant="h4" fontWeight="800" gutterBottom>
            Pick a tag to browse
          </Typography>
          <Typography variant="body1" color="text.secondary" className="deck-list-empty-text">
            Search the list above for an existing archetype like "Aristocrats" or
            "Ninjutsu", or type a new name to propose one.
          </Typography>
        </Box>
      )}
    </Container>
  );
};
