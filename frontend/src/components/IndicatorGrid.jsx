import PropTypes from 'prop-types';
import { Card, CardContent, CardHeader, Grid, Typography, Chip, Stack } from '@mui/material';

const formatValue = (key, value) => {
  if (key.includes('rsi')) {
    return `${value.toFixed(2)} RSI`;
  }
  if (key.includes('atr')) {
    return value.toFixed(2);
  }
  return `$${value.toFixed(2)}`;
};

const IndicatorGrid = ({ indicators }) => {
  const entries = Object.entries(indicators || {});

  return (
    <Card>
      <CardHeader title="Technical Indicator Snapshot" subheader="Last available market close" />
      <CardContent>
        <Grid container spacing={2}>
          {entries.map(([key, value]) => (
            <Grid item xs={12} sm={6} md={4} key={key}>
              <Stack spacing={0.5}>
                <Typography variant="subtitle2" color="text.secondary" textTransform="uppercase">
                  {key.replace(/_/g, ' ')}
                </Typography>
                <Typography variant="h6">{formatValue(key, value)}</Typography>
              </Stack>
            </Grid>
          ))}
        </Grid>
        <Chip
          sx={{ mt: 2 }}
          label="Indicators computed from Yahoo Finance OHLCV data"
          color="secondary"
          variant="outlined"
        />
      </CardContent>
    </Card>
  );
};

IndicatorGrid.propTypes = {
  indicators: PropTypes.object
};

export default IndicatorGrid;
