import { useMemo } from 'react';
import PropTypes from 'prop-types';
import { Card, CardContent, CardHeader } from '@mui/material';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);

const PredictionChart = ({ history, predictions, title }) => {
  const chartData = useMemo(() => {
    const historyDates = history.map((point) => point.date);
    const historyValues = history.map((point) => point.close);
    const predictionDates = predictions.map((point) => point.date);
    const predictionValues = predictions.map((point) => point.predicted_close);

    return {
      labels: [...historyDates, ...predictionDates],
      datasets: [
        {
          label: 'Historical Close',
          data: [...historyValues, ...Array(predictionValues.length).fill(null)],
          borderColor: '#00bcd4',
          backgroundColor: 'rgba(0, 188, 212, 0.2)',
          tension: 0.25,
          pointRadius: 0
        },
        {
          label: 'Forecast',
          data: [...Array(historyValues.length).fill(null), ...predictionValues],
          borderColor: '#ff9800',
          backgroundColor: 'rgba(255, 152, 0, 0.3)',
          borderDash: [6, 4],
          tension: 0.25,
          pointRadius: 3
        }
      ]
    };
  }, [history, predictions]);

  const options = useMemo(
    () => ({
      responsive: true,
      plugins: {
        legend: {
          position: 'top',
          labels: {
            color: '#cbd5f5'
          }
        },
        tooltip: {
          callbacks: {
            label: (context) => `${context.dataset.label}: $${context.parsed.y?.toFixed(2)}`
          }
        }
      },
      scales: {
        x: {
          ticks: {
            color: '#94a3b8'
          },
          grid: {
            color: 'rgba(148, 163, 184, 0.1)'
          }
        },
        y: {
          ticks: {
            color: '#94a3b8',
            callback: (value) => `$${value}`
          },
          grid: {
            color: 'rgba(148, 163, 184, 0.1)'
          }
        }
      }
    }),
    []
  );

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader title={title} />
      <CardContent>
        <Line data={chartData} options={options} height={220} />
      </CardContent>
    </Card>
  );
};

PredictionChart.propTypes = {
  history: PropTypes.arrayOf(
    PropTypes.shape({
      date: PropTypes.string.isRequired,
      close: PropTypes.number.isRequired
    })
  ).isRequired,
  predictions: PropTypes.arrayOf(
    PropTypes.shape({
      date: PropTypes.string.isRequired,
      predicted_close: PropTypes.number.isRequired
    })
  ).isRequired,
  title: PropTypes.string.isRequired
};

export default PredictionChart;
