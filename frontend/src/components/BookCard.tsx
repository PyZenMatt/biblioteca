import { Link } from "react-router-dom";
import type { BookSearchResult } from "../types/book";

interface BookCardProps {
  book: BookSearchResult;
}

export default function BookCard({ book }: BookCardProps) {
  return (
    <article className="book-card">
      <h3>
        <Link to={`/books/${book.id}`}>
          {book.title}
        </Link>
      </h3>

      <p className="book-author">
        {book.author || "Autore sconosciuto"}
      </p>

      <div className="book-metadata">
        <span>{book.publisher || "Editore sconosciuto"}</span>
        <span>{book.year || "Anno sconosciuto"}</span>
        <span className="badge">
          {book.extension.toUpperCase()}
        </span>
      </div>
    </article>
  );
}