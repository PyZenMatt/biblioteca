import { useParams, useNavigate } from "react-router-dom";
import { useBook } from "../hooks/useBook";
import { useBookSources } from "../hooks/useBookSources";

export default function BookDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const bookId = Number(id);

  const { data: book, isLoading, isError, error } =
    useBook(bookId);
  const {
    data: sourceData,
    isLoading: areSourcesLoading,
    isError: areSourcesInError,
    error: sourceError,
    refetch: searchSources,
  } = useBookSources(bookId);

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

  const rightsLabels = {
    public_domain: "Dominio pubblico",
    open_license: "Licenza aperta",
    restricted: "Con restrizioni",
    unknown: "Non noto",
  };

  const availabilityLabels = {
    available: "Disponibile",
    unavailable: "Non disponibile",
    unverified: "Non verificata",
  };

  const matchLabels = {
    metadata_reference: "Riferimento nei metadati",
    bibliographic_match: "Corrispondenza bibliografica",
    exact_file_match: "Corrispondenza esatta del file",
  };

  const providerLabels = {
    pilimi: "PiLiMi",
    internet_archive: "Internet Archive",
  };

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

      <section className="source-section">
        <h3>Fonti torrent</h3>
        <button
          type="button"
          className="source-search-button"
          onClick={() => searchSources()}
          disabled={areSourcesLoading}
        >
          Cerca torrent
        </button>

        {areSourcesLoading && (
          <p role="status">Ricerca delle fonti in corso...</p>
        )}

        {areSourcesInError && (
          <p role="alert">
            {sourceError instanceof Error
              ? sourceError.message
              : "Errore durante la ricerca delle fonti."}
          </p>
        )}

        {sourceData && sourceData.sources.length === 0 && (
          <p>Nessuna fonte trovata.</p>
        )}

        {sourceData && sourceData.sources.length > 0 && (
          <div className="source-list">
            {sourceData.sources.map((source, index) => (
              <article
                className="source-card"
                key={`${source.provider}-${source.external_id}-${index}`}
              >
                <h4>{providerLabels[source.provider]}</h4>
                {source.provider === "pilimi" && (
                  <p className="source-warning">
                    Riferimento archivistico non verificato:
                    nessun recupero esterno automatico.
                  </p>
                )}
                <dl className="source-grid">
                  <div>
                    <dt>Titolo</dt>
                    <dd>{source.title || "Non disponibile"}</dd>
                  </div>
                  <div>
                    <dt>Autore</dt>
                    <dd>{source.author || "Non disponibile"}</dd>
                  </div>
                  <div>
                    <dt>Anno</dt>
                    <dd>{source.year || "Non disponibile"}</dd>
                  </div>
                  <div>
                    <dt>Formati</dt>
                    <dd>
                      {source.formats.length > 0
                        ? source.formats.join(", ")
                        : "Non disponibili"}
                    </dd>
                  </div>
                  <div>
                    <dt>Nome torrent</dt>
                    <dd>{source.torrent_name || "Non disponibile"}</dd>
                  </div>
                  <div>
                    <dt>Disponibilita</dt>
                    <dd>
                      {availabilityLabels[source.availability_status]}
                    </dd>
                  </div>
                  <div>
                    <dt>Diritti</dt>
                    <dd>{rightsLabels[source.rights_status]}</dd>
                  </div>
                  <div>
                    <dt>Tipo di corrispondenza</dt>
                    <dd>{matchLabels[source.match_type]}</dd>
                  </div>
                </dl>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}