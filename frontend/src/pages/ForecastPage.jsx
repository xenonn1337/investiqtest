import { useEffect, useMemo, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CardHeader,
  Grid,
  MenuItem,
  Stack,
  TextField,
  Typography
} from '@mui/material';
import PredictionChart from '../components/PredictionChart.jsx';
import IndicatorGrid from '../components/IndicatorGrid.jsx';
import TradingViewWidget from '../components/TradingViewWidget.jsx';
import { useApi, useHealthCheck } from '../hooks/useApi.js';

const popularSymbols = ['AAPL', 'MSFT', 'NVDA', 'TSLA', 'META', 'AMZN', 'SPY'];

const ForecastPage = () => {
  const [symbol, setSymbol] = useState('AAPL');
  const [horizon, setHorizon] = useState(14);
  const [sequenceLength, setSequenceLength] = useState(30);
  const [result, setResult] = useState(null);

  const { request, loading, error } = useApi('/predict');
  const { healthy, checked, check } = useHealthCheck();

  useEffect(() => {
    check();
  }, [check]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    const data = await request({ symbol, horizon, sequence_length: sequenceLength });
    setResult(data);
  };

  const history = useMemo(() => result?.history || [], [result]);
  const predictions = useMemo(() => result?.predictions || [], [result]);

  return (
    <Stack spacing={3}>
      {!healthy && checked && (
        <Alert severity="warning">
          The backend API is not reachable. Ensure the FastAPI server is running on port 8000.
        </Alert>
      )}
      <Card>
        <CardHeader title="Generate Forecast" subheader="Train an LSTM forecaster on the fly using Yahoo Finance data" />
        <CardContent>
          <Box component="form" onSubmit={handleSubmit} display="flex" gap={2} flexWrap="wrap">
            <TextField
              label="Ticker Symbol"
              value={symbol}
              onChange={(event) => setSymbol(event.target.value.toUpperCase())}
              select
              sx={{ minWidth: 160 }}
            >
              {popularSymbols.map((ticker) => (
                <MenuItem value={ticker} key={ticker}>
                  {ticker}
                </MenuItem>
              ))}
            </TextField>
            <TextField
              label="Forecast Horizon (business days)"
              type="number"
              value={horizon}
              onChange={(event) => setHorizon(Number(event.target.value))}
              inputProps={{ min: 1, max: 60 }}
            />
            <TextField
              label="Sequence Length"
              type="number"
              value={sequenceLength}
              onChange={(event) => setSequenceLength(Number(event.target.value))}
              inputProps={{ min: 10, max: 90 }}
            />
            <Button type="submit" variant="contained" disabled={loading}>
              {loading ? 'Training model…' : 'Forecast'}
            </Button>
          </Box>
          <Typography variant="caption" color="text.secondary" display="block" mt={2}>
            We engineer indicators such as SMA, EMA, RSI, MACD, Bollinger Bands, and ATR as features to boost the
            predictive power of the neural network.
          </Typography>
          {error && (
            <Alert sx={{ mt: 2 }} severity="error">
              {error}
            </Alert>
          )}
        </CardContent>
      </Card>

      {result && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <PredictionChart
              history={history.slice(-120)}
              predictions={predictions}
              title={`${result.symbol} — ${horizon}-Day Price Projection`}
            />
          </Grid>
          <Grid item xs={12} md={4}>
            <IndicatorGrid indicators={result.indicators} />
          </Grid>
          <Grid item xs={12}>
            <TradingViewWidget symbol={result.symbol} />
          </Grid>
        </Grid>
      )}
    </Stack>
  );
};

export default ForecastPage;
