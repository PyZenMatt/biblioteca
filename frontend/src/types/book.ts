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

export type RightsStatus =
  | "public_domain"
  | "open_license"
  | "restricted"
  | "unknown";

export type AvailabilityStatus =
  | "available"
  | "unavailable"
  | "unverified";

export type SourceMatchType =
  | "metadata_reference"
  | "bibliographic_match"
  | "exact_file_match";

export interface SourceResult {
  provider: "pilimi" | "internet_archive";
  external_id: string | null;
  title: string | null;
  author: string | null;
  year: string | null;
  formats: string[];
  torrent_name: string | null;
  torrent_url: string | null;
  rights_status: RightsStatus;
  availability_status: AvailabilityStatus;
  match_type: SourceMatchType;
}

export interface ProviderStatus {
  status: "ok" | "failure" | "skipped";
  error: string | null;
}

export interface SourceResponse {
  book_id: number;
  sources: SourceResult[];
  providers: {
    pilimi: ProviderStatus;
    internet_archive: ProviderStatus;
  };
}