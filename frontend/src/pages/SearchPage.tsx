import { useSearchParams } from "react-router-dom";

import SearchBar from "../components/SearchBar";
import BookCard from "../components/BookCard";
import Pagination from "../components/Pagination";

import { useBookSearch } from "../hooks/useBookSearch";

export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const query = searchParams.get("q") || "";

  const rawPage = Number(searchParams.get("page") || 1);

  const page =
    Number.isSafeInteger(rawPage) && rawPage > 0
      ? rawPage
      : 1;

  const {
    data,
    isLoading,
    isError,
    error,
  } = useBookSearch(query, page);

  function handleSearch(value: string) {
    if (!value) {
      setSearchParams({});
      return;
    }

    setSearchParams({
      q: value,
      page: "1",
    });
  }

  function handlePageChange(nextPage: number) {
    setSearchParams({
      q: query,
      page: String(nextPage),
    });

    window.scrollTo(0, 0);
  }

  return (
    <section>
      <h2>Catalogo bibliografico</h2>

      <p>Consulta oltre 219.000 record bibliografici italiani.</p>

      <SearchBar
        key={query}
        initialValue={query}
        onSearch={handleSearch}
      />

      {!query && (
        <p>Inserisci un titolo, un autore o una parola chiave.</p>
      )}

      {isLoading && <p>Ricerca in corso...</p>}

      {isError && (
        <p role="alert">
          {error.message}
        </p>
      )}

      {data && (
        <>
          <p className="results-count">
            {data.count.toLocaleString("it-IT")} risultati
          </p>

          {data.count === 0 && (
            <p>Nessun risultato trovato.</p>
          )}

          <div className="book-list">
            {data.results.map((book) => (
              <BookCard key={book.id} book={book} />
            ))}
          </div>

          <Pagination
            page={page}
            totalPages={data.total_pages}
            onPageChange={handlePageChange}
          />
        </>
      )}
    </section>
  );
}