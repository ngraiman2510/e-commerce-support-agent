import { Link } from "react-router-dom";
import { Minus, Plus, Trash2, ShoppingBag, ArrowRight } from "lucide-react";
import { useCart } from "../context/CartContext";

export default function CartPage() {
  const { items, count, total, loading, error, removeItem, setQuantity } =
    useCart();
  return (
    <div className="page-content cart-page">
      <div className="page-intro">
        <div className="eyebrow">YOUR WORKSPACE</div>
        <h1>
          Model cart<span>.</span>
        </h1>
        <p>Review the models you want to use in your project.</p>
      </div>
      {loading ? (
        <div className="empty-state">Loading cart from FastAPI…</div>
      ) : error && !items.length ? (
        <div className="empty-state">
          Could not load cart: {error}. Make sure the FastAPI backend is
          running.
        </div>
      ) : !items.length ? (
        <div className="cart-empty">
          <div className="empty-icon">
            <ShoppingBag size={28} />
          </div>
          <h2>Your cart is waiting for a model.</h2>
          <p>Explore the catalogue and add models to your workspace.</p>
          <Link to="/" className="button button-primary">
            Browse models <ArrowRight size={16} />
          </Link>
        </div>
      ) : (
        <div className="cart-layout">
          <section className="cart-items">
            <div className="cart-list-head">
              <strong>Selected models ({count})</strong>
              <span>Pricing shown for reference</span>
            </div>
            {items.map(({ product, quantity }) => (
              <article className="cart-item" key={product.id}>
                <div className={`cart-thumb ${product.color}`}>
                  {product.icon}
                </div>
                <div className="cart-item-info">
                  <h3>{product.name}</h3>
                  <p>
                    {product.category} · {product.provider}
                  </p>
                  <span>
                    ${product.price} / {product.unit}
                  </span>
                </div>
                <div className="quantity-control">
                  <button
                    onClick={() => setQuantity(product.id, quantity - 1)}
                    aria-label="Decrease quantity"
                  >
                    <Minus size={14} />
                  </button>
                  <span>{quantity}</span>
                  <button
                    onClick={() => setQuantity(product.id, quantity + 1)}
                    aria-label="Increase quantity"
                  >
                    <Plus size={14} />
                  </button>
                </div>
                <strong className="line-total">
                  ${(product.price * quantity).toFixed(2)}
                </strong>
                <button
                  className="remove-button"
                  onClick={() => removeItem(product.id)}
                  aria-label="Remove model"
                >
                  <Trash2 size={17} />
                </button>
              </article>
            ))}
          </section>
          <aside className="summary-card">
            <div className="eyebrow">SUMMARY</div>
            <h2>Workspace estimate</h2>
            <div className="summary-row">
              <span>Models selected</span>
              <strong>{count}</strong>
            </div>
            <div className="summary-row">
              <span>Estimated unit total</span>
              <strong>${total.toFixed(2)}</strong>
            </div>
            <div className="summary-total">
              <span>Subtotal</span>
              <strong>${total.toFixed(2)}</strong>
            </div>
            <p>
              Usage-based model pricing is illustrative. Actual costs depend on
              provider usage and token volume.
            </p>
            <Link to="/setup" className="button button-primary full-button">
              Continue to setup <ArrowRight size={16} />
            </Link>
            <Link to="/" className="continue-link">
              Continue exploring
            </Link>
          </aside>
        </div>
      )}
    </div>
  );
}
