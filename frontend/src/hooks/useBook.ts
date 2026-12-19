import { useQuery } from "@tanstack/react-query";
import { getBook } from "../api/catalog";

export function useBook(id: number) {
  return useQuery({
    queryKey: ["books", "detail", id],
    queryFn: ({ signal }) => getBook(id, signal),
    enabled: Number.isSafeInteger(id) && id > 0,
  });
}