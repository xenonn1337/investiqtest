import { useCallback, useState } from 'react';
import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export const useApi = (endpoint, method = 'post') => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const request = useCallback(
    async (payload) => {
      setLoading(true);
      setError(null);
      try {
        const response = await axios({
          method,
          url: `${API_BASE}${endpoint}`,
          data: payload
        });
        return response.data;
      } catch (err) {
        setError(err.response?.data?.detail || err.message);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [endpoint, method]
  );

  return { request, loading, error };
};

export const useHealthCheck = () => {
  const [healthy, setHealthy] = useState(false);
  const [checked, setChecked] = useState(false);

  const check = useCallback(async () => {
    try {
      await axios.get(`${API_BASE}/health`);
      setHealthy(true);
    } catch (err) {
      setHealthy(false);
    } finally {
      setChecked(true);
    }
  }, []);

  return { healthy, checked, check };
};
