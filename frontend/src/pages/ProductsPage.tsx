import { useEffect, useMemo, useState } from "react";
import { Search, SlidersHorizontal, Sparkles, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import ProductCard from "../components/ProductCard";
import type { Product } from "../types";

const categories = [
  "All models",
  "Chat & reasoning",
  "Code generation",
  "Embeddings",
  "Vision",
  "Reasoning",
];

export default function ProductsPage() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All models");
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => {
    api
      .getProducts()
      .then(setProducts)
      .catch((err: unknown) => {
        setError(
          err instanceof Error ? err.message : "Unable to load products",
        );
      })
      .finally(() => setLoading(false));
  }, []);
  const filtered = useMemo(
    () =>
      products.filter(
        (p) =>
          (category === "All models" || p.category === category) &&
          `${p.name} ${p.description} ${p.tags.join(" ")}`
            .toLowerCase()
            .includes(query.toLowerCase()),
      ),
    [products, query, category],
  );

  return (
    <div className="page-content">
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow">
            <Sparkles size={14} /> THE MODEL MARKETPLACE
          </div>
          <h1>
            Find the right model.
            <br />
            <span>Build something great.</span>
          </h1>
          <p>
            Explore AI models for chat, code, vision and retrieval. Compare
            capabilities, add models to your workspace, and get started in
            minutes.
          </p>
          <div className="hero-actions">
            <a href="#catalogue" className="button button-primary">
              Explore models <ArrowRight size={17} />
            </a>
            <Link to="/setup" className="button button-secondary">
              Read quickstart
            </Link>
          </div>
          <div className="hero-trust">
            <span>
              <i /> Local-first setup
            </span>
            <span>
              <i /> Simple API access
            </span>
            <span>
              <i /> Built for developers
            </span>
          </div>
        </div>
        <div className="hero-visual">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
          <div className="hero-core">
            <BotGraphic />
          </div>
          <div className="float-chip chip-one">✦ Reasoning</div>
          <div className="float-chip chip-two">⌘ Code</div>
          <div className="float-chip chip-three">◎ Embeddings</div>
          <div className="hero-glow" />
        </div>
      </section>
      <section className="stats-strip">
        <div>
          <strong>06</strong>
          <span>Curated models</span>
        </div>
        <div>
          <strong>04</strong>
          <span>Model categories</span>
        </div>
        <div>
          <strong>API</strong>
          <span>Developer ready</span>
        </div>
        <div>
          <strong>Local</strong>
          <span>Your environment</span>
        </div>
      </section>
      <section id="catalogue" className="catalogue-section">
        <div className="section-heading">
          <div>
            <div className="eyebrow">MODEL CATALOGUE</div>
            <h2>Explore the collection</h2>
            <p>Pick a model that matches your workload.</p>
          </div>
          <div className="catalogue-count">
            {filtered.length} models available
          </div>
        </div>
        <div className="catalogue-tools">
          <div className="search-box">
            <Search size={18} />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search models, capabilities…"
            />
          </div>
          <div className="filter-label">
            <SlidersHorizontal size={16} /> Filter
          </div>
        </div>
        <div className="category-tabs">
          {categories.map((c) => (
            <button
              key={c}
              onClick={() => setCategory(c)}
              className={category === c ? "active" : ""}
            >
              {c}
            </button>
          ))}
        </div>
        {loading ? (
          <div className="empty-state">Loading products from FastAPI…</div>
        ) : error ? (
          <div className="empty-state">
            Could not load products: {error}. Make sure the FastAPI backend is
            running.
          </div>
        ) : filtered.length ? (
          <div className="product-grid">
            {filtered.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
        ) : (
          <div className="empty-state">
            No models match your search. Try another keyword or category.
          </div>
        )}
      </section>
    </div>
  );
}
function BotGraphic() {
  return (
    <div className="bot-graphic">
      <div className="bot-head">
        <span />
        <span />
      </div>
      <div className="bot-smile" />
    </div>
  );
}
