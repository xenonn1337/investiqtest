import { useMemo, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CardHeader,
  Grid,
  Stack,
  TextField
} from '@mui/material';
import dayjs from 'dayjs';
import PredictionChart from '../components/PredictionChart.jsx';
import MetricsBoard from '../components/MetricsBoard.jsx';
import { useApi } from '../hooks/useApi.js';

const BacktestPage = () => {
  const [symbol, setSymbol] = useState('AAPL');
  const [anchorDate, setAnchorDate] = useState(dayjs().subtract(90, 'day').format('YYYY-MM-DD'));
  const [horizon, setHorizon] = useState(10);
  const [sequenceLength, setSequenceLength] = useState(30);
  const [result, setResult] = useState(null);

  const { request, loading, error } = useApi('/evaluate');

  const handleSubmit = async (event) => {
    event.preventDefault();
    const data = await request({
      symbol,
      anchor_date: anchorDate,
      horizon,
      sequence_length: sequenceLength
    });
    setResult(data);
  };

  const chartHistory = useMemo(() => {
    if (!result) return [];
    return result.actual.map((point) => ({ date: point.date, close: point.actual_close || 0 }));
  }, [result]);

  const chartPredictions = useMemo(() => {
    if (!result) return [];
    return result.predicted.map((point) => ({ date: point.date, predicted_close: point.predicted_close || 0 }));
  }, [result]);

  return (
    <Stack spacing={3}>
      <Card>
        <CardHeader title="Backtest Forecast" subheader="Replay historical forecasts and compute error metrics" />
        <CardContent>
          <Box component="form" onSubmit={handleSubmit} display="flex" gap={2} flexWrap="wrap">
            <TextField
              label="Ticker Symbol"
              value={symbol}
              onChange={(event) => setSymbol(event.target.value.toUpperCase())}
              sx={{ minWidth: 180 }}
            />
            <TextField
              label="Anchor Date"
              type="date"
              value={anchorDate}
              onChange={(event) => setAnchorDate(event.target.value)}
              InputLabelProps={{ shrink: true }}
            />
            <TextField
              label="Horizon"
              type="number"
              value={horizon}
              onChange={(event) => setHorizon(Number(event.target.value))}
              inputProps={{ min: 3, max: 60 }}
            />
            <TextField
              label="Sequence Length"
              type="number"
              value={sequenceLength}
              onChange={(event) => setSequenceLength(Number(event.target.value))}
              inputProps={{ min: 10, max: 90 }}
            />
            <Button type="submit" variant="contained" disabled={loading}>
              {loading ? 'Evaluating…' : 'Run Backtest'}
            </Button>
          </Box>
          {error && (
            <Alert sx={{ mt: 2 }} severity="error">
              {error}
            </Alert>
          )}
        </CardContent>
      </Card>

      {result && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <PredictionChart history={chartHistory} predictions={chartPredictions} title={`${result.symbol} Backtest`} />
          </Grid>
          <Grid item xs={12}>
            <MetricsBoard metrics={result.metrics} />
          </Grid>
        </Grid>
      )}
    </Stack>
  );
};

export default BacktestPage;
