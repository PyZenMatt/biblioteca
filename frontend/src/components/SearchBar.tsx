import { useState } from "react";
import type { FormEvent } from "react";

interface SearchBarProps {
  initialValue: string;
  onSearch: (query: string) => void;
}

export default function SearchBar({
  initialValue,
  onSearch,
}: SearchBarProps) {
  const [value, setValue] = useState(initialValue);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSearch(value.trim());
  }

  return (
    <form className="search-bar" onSubmit={handleSubmit}>
      <input
        type="search"
        aria-label="Cerca nel catalogo"
        placeholder="Titolo, autore, parola chiave..."
        value={value}
        onChange={(event) => setValue(event.target.value)}
        maxLength={250}
      />

      <button type="submit">
        Cerca
      </button>
    </form>
  );
}