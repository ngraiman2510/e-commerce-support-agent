import { Link } from "react-router-dom";
import { ArrowUpRight, Plus } from "lucide-react";
import { useCart } from "../context/CartContext";
import type { Product } from "../types";

interface ProductCardProps {
  product: Product;
}

export default function ProductCard({ product }: ProductCardProps) {
  const { addItem } = useCart();
  return (
    <article className="product-card">
      <div className={`product-art ${product.color}`}>
        <span>{product.icon}</span>
        <small>{product.category}</small>
      </div>
      <div className="product-card-body">
        <div className="product-provider">{product.provider}</div>
        <h3>{product.name}</h3>
        <p>{product.description}</p>
        <div className="tag-row">
          {product.tags.map((tag) => (
            <span className="tag" key={tag}>
              {tag}
            </span>
          ))}
        </div>
        <div className="product-card-bottom">
          <div>
            <strong>${product.price}</strong>
            <small> / {product.unit}</small>
          </div>
          <div className="card-actions">
            <Link
              className="icon-link"
              to={`/products/${product.id}`}
              aria-label={`View ${product.name}`}
            >
              <ArrowUpRight size={18} />
            </Link>
            <button
              className="add-button"
              onClick={() => addItem(product.id)}
              aria-label={`Add ${product.name} to cart`}
            >
              <Plus size={17} />
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
