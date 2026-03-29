import { useEffect, useState } from "react";

interface AsyncState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function useAsyncData<T>(loader: () => Promise<T>, deps: unknown[] = []) {
  const [state, setState] = useState<AsyncState<T>>({
    data: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    let mounted = true;
    setState({ data: null, loading: true, error: null });

    loader()
      .then((data) => {
        if (!mounted) {
          return;
        }
        setState({ data, loading: false, error: null });
      })
      .catch((err: Error) => {
        if (!mounted) {
          return;
        }
        setState({ data: null, loading: false, error: err.message });
      });

    return () => {
      mounted = false;
    };
  }, deps);

  return state;
}
