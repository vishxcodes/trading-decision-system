import { useEffect, useState } from "react";

interface FetchState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

const cache = new Map<string, unknown>();

export function useJsonData<T>(url: string | null): FetchState<T> {
  const [state, setState] = useState<FetchState<T>>(() => {
    if (!url) return { data: null, loading: false, error: null };
    if (cache.has(url)) {
      return { data: cache.get(url) as T, loading: false, error: null };
    }
    return { data: null, loading: true, error: null };
  });

  useEffect(() => {
    if (!url) {
      setState({ data: null, loading: false, error: null });
      return;
    }
    if (cache.has(url)) {
      setState({ data: cache.get(url) as T, loading: false, error: null });
      return;
    }

    let cancelled = false;
    setState({ data: null, loading: true, error: null });

    fetch(url)
      .then((res) => {
        if (!res.ok) throw new Error(`Failed to load ${url} (${res.status})`);
        return res.json() as Promise<T>;
      })
      .then((json) => {
        cache.set(url, json);
        if (!cancelled) setState({ data: json, loading: false, error: null });
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          const msg = err instanceof Error ? err.message : "Failed to load data";
          setState({ data: null, loading: false, error: msg });
        }
      });

    return () => {
      cancelled = true;
    };
  }, [url]);

  return state;
}
