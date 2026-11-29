import React from "react";
import { Box, Typography, Paper } from "@mui/material";
import AttachMoneyIcon from "@mui/icons-material/AttachMoney";

interface PriceSummaryProps {
  totalValueUsd?: number;
}

export const PriceSummary: React.FC<PriceSummaryProps> = ({ totalValueUsd }) => {
  if (totalValueUsd === undefined) return null;

  return (
    <Paper variant="outlined" sx={{ p: 2, mb: 4, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
        <AttachMoneyIcon color="primary" fontSize="small" />
        <Typography variant="subtitle2" color="text.secondary" fontWeight="bold">
          ESTIMATED DECK VALUE
        </Typography>
      </Box>
      <Typography variant="h6" fontWeight="900" color="primary.main">
        ${totalValueUsd.toFixed(2)}
      </Typography>
    </Paper>
  );
};
