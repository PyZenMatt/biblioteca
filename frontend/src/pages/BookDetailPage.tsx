import { useParams, useNavigate } from "react-router-dom";
import { useBook } from "../hooks/useBook";

export default function BookDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const bookId = Number(id);

  const { data: book, isLoading, isError, error } =
    useBook(bookId);

  if (!Number.isSafeInteger(bookId) || bookId <= 0) {
    return <p>Identificativo non valido.</p>;
  }

  if (isLoading) {
    return <p>Caricamento scheda...</p>;
  }

  if (isError) {
    return <p role="alert">{error.message}</p>;
  }

  if (!book) {
    return <p>Libro non trovato.</p>;
  }

  const metadata = [
    ["Editore", book.publisher],
    ["Anno", book.year],
    ["Lingua", book.language],
    ["Formato", book.extension?.toUpperCase()],
    ["Pagine", book.pages],
    ["Collana", book.series],
    ["Volume", book.volume],
    ["Edizione", book.edition],
    [
      "Dimensione",
      book.filesize
        ? `${(book.filesize / 1024 ** 2).toFixed(2)} MiB`
        : null,
    ],
    ["Identificativo", book.id],
    ["MD5", book.md5],
  ];

  return (
    <section className="book-detail">
      <button
        className="back-button"
        onClick={() => navigate(-1)}
      >
        Torna indietro
      </button>

      <h2>{book.title}</h2>

      <p className="detail-author">
        {book.author || "Autore sconosciuto"}
      </p>

      <h3>Informazioni bibliografiche</h3>

      <dl className="metadata-grid">
        {metadata.map(([label, value]) => (
          <div className="metadata-row" key={label}>
            <dt>{label}</dt>
            <dd>{value ?? "Non disponibile"}</dd>
          </div>
        ))}
      </dl>

      <h3>Descrizione</h3>

      <p className="book-description">
        {book.description || "Descrizione non disponibile."}
      </p>
    </section>
  );
}