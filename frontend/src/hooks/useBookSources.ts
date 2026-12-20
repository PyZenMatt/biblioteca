import { useQuery } from "@tanstack/react-query";

import { searchBookSources } from "../api/catalog";

export function useBookSources(id: number) {
  return useQuery({
    queryKey: ["books", "sources", id],
    queryFn: ({ signal }) => searchBookSources(id, signal),
    enabled: false,
  });
}
