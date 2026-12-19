import { NavLink, Outlet } from "react-router-dom";

export default function MainLayout() {
  return (
    <div className="app">
      <header className="header">
        <h1>Biblioteca</h1>

        <nav>
          <NavLink to="/" end>
            Catalogo
          </NavLink>

          <NavLink to="/library">
            La mia biblioteca
          </NavLink>
        </nav>
      </header>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}