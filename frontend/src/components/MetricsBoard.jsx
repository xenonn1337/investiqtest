import PropTypes from 'prop-types';
import { Card, CardContent, CardHeader, Grid, Typography, LinearProgress, Stack } from '@mui/material';

const MetricCard = ({ label, value, suffix = '' }) => (
  <Stack spacing={1}>
    <Typography variant="subtitle2" color="text.secondary" textTransform="uppercase">
      {label}
    </Typography>
    <Typography variant="h5" fontWeight={700}>
      {value.toFixed(2)}{suffix}
    </Typography>
    <LinearProgress
      variant="determinate"
      value={Math.min(100, Math.max(0, (value / (suffix === '%' ? 100 : value || 1)) * 100))}
      color="primary"
      sx={{ height: 6, borderRadius: 999 }}
    />
  </Stack>
);

MetricCard.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.number.isRequired,
  suffix: PropTypes.string
};

const MetricsBoard = ({ metrics }) => (
  <Card>
    <CardHeader title="Backtest Performance" subheader="Error metrics based on actual close prices" />
    <CardContent>
      <Grid container spacing={3}>
        <Grid item xs={12} md={3}>
          <MetricCard label="MAE" value={metrics.mae || 0} />
        </Grid>
        <Grid item xs={12} md={3}>
          <MetricCard label="RMSE" value={metrics.rmse || 0} />
        </Grid>
        <Grid item xs={12} md={3}>
          <MetricCard label="MAPE" value={metrics.mape || 0} suffix="%" />
        </Grid>
        <Grid item xs={12} md={3}>
          <MetricCard label="Direction Accuracy" value={metrics.direction_accuracy || 0} suffix="%" />
        </Grid>
      </Grid>
    </CardContent>
  </Card>
);

MetricsBoard.propTypes = {
  metrics: PropTypes.shape({
    mae: PropTypes.number,
    rmse: PropTypes.number,
    mape: PropTypes.number,
    direction_accuracy: PropTypes.number
  })
};

export default MetricsBoard;
