import { useMemo } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import {
  AppBar,
  Box,
  Container,
  IconButton,
  Toolbar,
  Typography,
  Button,
  Stack
} from '@mui/material';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';

const AppLayout = () => {
  const location = useLocation();
  const activePath = useMemo(() => location.pathname, [location.pathname]);

  return (
    <Box minHeight="100vh" display="flex" flexDirection="column">
      <AppBar position="static" color="transparent" elevation={0} sx={{ backdropFilter: 'blur(8px)' }}>
        <Toolbar>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ flexGrow: 1 }}>
            <IconButton color="primary" edge="start">
              <TrendingUpIcon />
            </IconButton>
            <Typography variant="h6" fontWeight={700} letterSpacing={1}>
              InvestIQ Forecasting Studio
            </Typography>
          </Stack>
          <Stack direction="row" spacing={2}>
            <Button
              component={Link}
              to="/"
              variant={activePath === '/' ? 'contained' : 'text'}
              color="primary"
            >
              Forecast
            </Button>
            <Button
              component={Link}
              to="/backtest"
              variant={activePath.includes('backtest') ? 'contained' : 'text'}
              color="primary"
            >
              Backtest
            </Button>
          </Stack>
        </Toolbar>
      </AppBar>
      <Container maxWidth="lg" sx={{ py: 4, flexGrow: 1 }}>
        <Outlet />
      </Container>
      <Box component="footer" py={3} textAlign="center" color="text.secondary">
        <Typography variant="caption">
          Data powered by Yahoo Finance. Predictions generated with a multi-layer LSTM model.
        </Typography>
      </Box>
    </Box>
  );
};

export default AppLayout;
