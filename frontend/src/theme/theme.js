import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00bcd4'
    },
    secondary: {
      main: '#ff9800'
    },
    background: {
      default: '#0f172a',
      paper: '#1e293b'
    }
  },
  typography: {
    fontFamily: '"Inter", "Roboto", sans-serif'
  },
  shape: {
    borderRadius: 12
  }
});

export default theme;
