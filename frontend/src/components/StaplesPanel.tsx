import React, { useState } from 'react';
import { Box, Typography, TextField, Stack, Divider, Chip } from '@mui/material';
import type { StapleCard } from '../types/mtg';
import { FORMATS } from '../utils/formats';
import { MOCK_STAPLES } from '../mocks/staples';
import { useCardHover } from '../context/useCardHover';
import { CardGlyphIcon } from './icons/CardGlyphIcon';

// Only these formats are covered by the (parked) MTGGoldfish staples source.
// The picker still lists every format so it won't need reshaping later --
// formats outside this set just render an empty list, same as a real API
// returning no rows.
const FORMATS_WITH_STAPLES = new Set([
    'Commander', 'Standard', 'Modern', 'Pioneer', 'Legacy', 'Vintage', 'Pauper',
]);

export const StaplesPanel: React.FC = () => {
    const [format, setFormat] = useState('Commander');
    const { setHoveredCard } = useCardHover();

    // TODO: replace with a real query keyed on `format` once staples ingestion
    // (Phase 15, currently parked) ships -- this is mock data only.
    const staples: StapleCard[] = FORMATS_WITH_STAPLES.has(format) ? MOCK_STAPLES : [];

    return (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Stack direction="row" alignItems="center" justifyContent="space-between">
                <Typography variant="h6" fontWeight="900" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <CardGlyphIcon /> Format Staples
                </Typography>
                <TextField
                    select
                    value={format}
                    onChange={(e) => setFormat(e.target.value)}
                    size="small"
                    SelectProps={{ native: true }}
                    sx={{ width: 160, '& .MuiInputBase-input': { py: 0.5 } }}
                >
                    {FORMATS.map((fmt) => (
                        <option key={fmt} value={fmt}>{fmt}</option>
                    ))}
                </TextField>
            </Stack>
            <Divider />
            {staples.length === 0 ? (
                <Typography variant="body2" color="text.secondary" sx={{ py: 4, textAlign: 'center', opacity: 0.6 }}>
                    No staples data for {format} yet.
                </Typography>
            ) : (
                <Stack spacing={0.5}>
                    {staples.map((s) => (
                        <Box
                            key={s.card.id}
                            onMouseEnter={() => setHoveredCard(s.card)}
                            onMouseLeave={() => setHoveredCard(null)}
                            sx={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: 1.5,
                                px: 1.5,
                                py: 1,
                                borderRadius: 1,
                                '&:hover': { bgcolor: 'action.hover' },
                            }}
                        >
                            <Typography variant="body2" fontWeight="900" color="text.secondary" sx={{ width: 24, flexShrink: 0 }}>
                                #{s.rank}
                            </Typography>
                            <Typography variant="body2" fontWeight="700" sx={{ flex: '1 1 auto', minWidth: 0 }} noWrap>
                                {s.card.name}
                            </Typography>
                            <Box sx={{ width: 44, flexShrink: 0, textAlign: 'right', lineHeight: 1.15 }}>
                                <Typography variant="caption" color="text.secondary" component="div" sx={{ whiteSpace: 'nowrap' }}>
                                    {(s.pct_of_decks * 100).toFixed(0)}%
                                </Typography>
                                <Typography variant="caption" color="text.secondary" component="div" sx={{ whiteSpace: 'nowrap', opacity: 0.7 }}>
                                    {s.avg_copies.toFixed(1)}x
                                </Typography>
                            </Box>
                            <Chip
                                size="small"
                                label={s.owned_quantity > 0 ? `Owned: ${s.owned_quantity}` : 'Not owned'}
                                color={s.owned_quantity > 0 ? 'success' : 'default'}
                                variant={s.owned_quantity > 0 ? 'filled' : 'outlined'}
                                sx={{ flexShrink: 0, fontWeight: 700, '& .MuiChip-label': { px: 0.75 } }}
                            />
                        </Box>
                    ))}
                </Stack>
            )}
        </Box>
    );
};
