import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import type { Category } from "../types/mtg";

// The 9 categories are a fixed, backend-owned taxonomy (GET /categories/,
// already ordered by display_order) -- fetched once and cached indefinitely
// rather than refetched per consumer (DeckCard's override menu, DeckBuilder's
// grouped section headers).
export const useCategories = () => {
  return useQuery<Category[]>({
    queryKey: ["categories"],
    queryFn: async () => {
      const res = await apiClient.get("/categories/");
      return res.data;
    },
    staleTime: Infinity,
  });
};
