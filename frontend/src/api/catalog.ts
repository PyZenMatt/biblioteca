import { apiFetch } from "./client";

import type {
  Book,
  SearchParams,
  SearchResponse,
} from "../types/book";

export function searchBooks(
  params: SearchParams,
  signal?: AbortSignal
): Promise<SearchResponse> {
  const query = new URLSearchParams({
    q: params.q,
    page: String(params.page ?? 1),
    page_size: String(params.page_size ?? 25),
  });

  return apiFetch<SearchResponse>(
    `/catalog/search/?${query.toString()}`,
    { signal }
  );
}

export function getBook(
  id: number,
  signal?: AbortSignal
): Promise<Book> {
  return apiFetch<Book>(
    `/catalog/books/${id}/`,
    { signal }
  );
}