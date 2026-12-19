import { Routes, Route } from "react-router-dom";

import MainLayout from "./layouts/MainLayout";
import SearchPage from "./pages/SearchPage";
import BookDetailPage from "./pages/BookDetailPage";
import LibraryPage from "./pages/LibraryPage";

export default function App() {
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route index element={<SearchPage />} />

        <Route
          path="books/:id"
          element={<BookDetailPage />}
        />

        <Route
          path="library"
          element={<LibraryPage />}
        />

        <Route
          path="*"
          element={<h2>Pagina non trovata</h2>}
        />
      </Route>
    </Routes>
  );
}