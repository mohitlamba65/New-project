import { useCallback, useEffect, useState } from 'react';
import { apiClient } from '../services/apiClient';

export function useConversations() {
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const refresh = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await apiClient.listConversations();
      setItems(data);
    } catch (err) {
      setError(err.message || 'Failed to load conversations');
    } finally {
      setLoading(false);
    }
  }, []);

  const openConversation = useCallback(async (id) => {
    setError('');
    try {
      const data = await apiClient.getConversation(id);
      setSelected(data);
    } catch (err) {
      setError(err.message || 'Failed to load conversation details');
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return {
    items,
    selected,
    loading,
    error,
    refresh,
    openConversation,
  };
}
