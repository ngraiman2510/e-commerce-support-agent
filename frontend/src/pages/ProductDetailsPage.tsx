import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Check,
  ShoppingBag,
  Terminal,
  Zap,
  Layers,
} from "lucide-react";
import { api } from "../services/api";
import { useCart } from "../context/CartContext";
import type { Product } from "../types";

export default function ProductDetailsPage() {
  const { id } = useParams();
  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { addItem } = useCart();
  useEffect(() => {
    setLoading(true);
    setError("");
    if (!id) {
      setError("Product ID is missing");
      setLoading(false);
      return;
    }
    api
      .getProduct(id)
      .then(setProduct)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Unable to load product");
      })
      .finally(() => setLoading(false));
  }, [id]);
  if (loading)
    return (
      <div className="page-content empty-state">Loading product details…</div>
    );
  if (!product)
    return (
      <div className="page-content empty-state">
        {error || "Product not found"}. <Link to="/">Return to catalogue</Link>
      </div>
    );
  return (
    <div className="page-content detail-page">
      <Link to="/" className="back-link">
        <ArrowLeft size={16} /> Back to models
      </Link>
      <div className="detail-layout">
        <div className={`detail-art product-art ${product.color}`}>
          <span>{product.icon}</span>
          <small>{product.category}</small>
          <div className="detail-art-orbit" />
        </div>
        <div className="detail-info">
          <div className="eyebrow">{product.provider.toUpperCase()}</div>
          <h1>{product.name}</h1>
          <p className="detail-lead">{product.longDescription}</p>
          <div className="detail-tags">
            {product.tags.map((t) => (
              <span className="tag" key={t}>
                {t}
              </span>
            ))}
          </div>
          <div className="detail-price">
            <strong>${product.price}</strong>
            <span>per {product.unit}</span>
          </div>
          <button
            className="button button-primary detail-add"
            onClick={() => addItem(product.id)}
          >
            <ShoppingBag size={17} /> Add to cart
          </button>
          <div className="detail-metrics">
            <div>
              <Layers size={17} />
              <span>Context window</span>
              <strong>{product.context}</strong>
            </div>
            <div>
              <Zap size={17} />
              <span>Latency profile</span>
              <strong>{product.latency}</strong>
            </div>
            <div>
              <Check size={17} />
              <span>API access</span>
              <strong>Supported</strong>
            </div>
          </div>
        </div>
      </div>
      <section className="usage-panel">
        <div>
          <div className="eyebrow">GET STARTED</div>
          <h2>Use {product.name} in your app</h2>
          <p>
            Configure your local runtime or API credentials in Quickstart. The
            backend integration will provide a secure, server-side model
            connection.
          </p>
        </div>
        <Link to="/setup" className="button button-secondary">
          <Terminal size={16} /> View setup guide
        </Link>
      </section>
    </div>
  );
}
