import { useState, useEffect } from 'react';

// Simple in-memory cache to prevent redundant fetches when switching tabs
const cache = new Map();

export const useStaticData = (filename) => {
  const [data, setData] = useState(cache.get(filename) || null);
  const [loading, setLoading] = useState(!cache.has(filename));
  const [error, setError] = useState(null);

  useEffect(() => {
    if (cache.has(filename)) {
      return;
    }

    const fetchData = async () => {
      try {
        setLoading(true);
        // Assumes data is in the public directory
        const response = await fetch(`/data/${filename}`);
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const json = await response.json();
        cache.set(filename, json);
        setData(json);
      } catch (e) {
        console.error(`Failed to fetch ${filename}:`, e);
        setError(e);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [filename]);

  return { data, loading, error };
};
