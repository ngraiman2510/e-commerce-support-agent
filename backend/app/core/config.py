from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = APP_DIR / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
CART_FILE = DATA_DIR / "cart.json"
