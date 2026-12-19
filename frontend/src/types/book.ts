export interface BookSearchResult {
  id: number;
  title: string;
  author: string | null;
  publisher: string | null;
  year: string | null;
  extension: string;
  score: number;
}

export interface Book {
  id: number;
  title: string;
  author: string | null;
  publisher: string | null;
  year: string | null;
  language: string | null;
  extension: string | null;
  filesize: number | null;
  md5: string | null;
  description: string | null;
  series: string | null;
  volume: string | null;
  edition: string | null;
  pages: string | null;
}

export interface SearchResponse {
  query: string;
  count: number;
  page: number;
  page_size: number;
  total_pages: number;
  results: BookSearchResult[];
}

export interface SearchParams {
  q: string;
  page?: number;
  page_size?: number;
}