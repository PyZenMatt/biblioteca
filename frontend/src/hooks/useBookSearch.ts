import { useQuery } from "@tanstack/react-query";

import { searchBooks } from "../api/catalog";

export function useBookSearch(
  query: string,
  page = 1,
  pageSize = 25
) {
  return useQuery({
    queryKey: ["books", "search", query, page, pageSize],

    queryFn: ({ signal }) =>
      searchBooks(
        {
          q: query,
          page,
          page_size: pageSize,
        },
        signal
      ),

    enabled: query.trim().length > 0,
  });
}