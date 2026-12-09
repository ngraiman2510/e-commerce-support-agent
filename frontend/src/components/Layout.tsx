import { NavLink, Link, Outlet } from "react-router-dom";
import { Bot, ShoppingBag, BookOpen, LayoutGrid, Github } from "lucide-react";

import { useCart } from "../context/CartContext";
import { getSessionId } from "../services/session";
import ChatWidget from "./ChatWidget";

export default function Layout() {
  const { count, refreshCart } = useCart();

  const sessionId = getSessionId();

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link to="/" className="brand">
          <span className="brand-mark">
            <Bot size={20} />
          </span>

          <span>
            model<span className="brand-accent">bay</span>
          </span>
        </Link>

        <nav className="main-nav">
          <NavLink to="/" end>
            <LayoutGrid size={16} />
            Explore models
          </NavLink>

          <NavLink to="/setup">
            <BookOpen size={16} />
            Quickstart
          </NavLink>
        </nav>

        <div className="top-actions">
          <a
            className="docs-link"
            href="https://ollama.com/"
            target="_blank"
            rel="noreferrer"
          >
            <Github size={16} />
            Local model guide
          </a>

          <NavLink className="cart-link" to="/cart">
            <ShoppingBag size={18} />
            Cart
            <span className="cart-count">{count}</span>
          </NavLink>
        </div>
      </header>

      <main className="page-wrap">
        <Outlet />
      </main>

      <footer className="footer">
        <span>© 2026 ModelBay</span>
        <span>Build with models. Ship with confidence.</span>
      </footer>

      <ChatWidget
        key={sessionId}
        sessionId={sessionId}
        onCartChanged={refreshCart}
      />
    </div>
  );
}
