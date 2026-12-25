# Shopify Dawn Theme Customization — Color Variants on Collection Pages

Customized **Shopify Dawn 15.3.0** theme displaying color variant cards and interactive variant handling directly on collection pages, built for the Coalition Technologies Shopify Developer Skills Test.

## Key Customizations

- `dawn/dawn-15.3.0/templates/collection.with-variants.liquid` — Alternative collection template dedicated to variant-expanded product grids.
- `dawn/dawn-15.3.0/sections/main-collection-product-grid-with-variants.liquid` — Section rendering each product color variant as an individual card on the collection grid.
- `dawn/dawn-15.3.0/snippets/card-product.liquid` — Extended to accept optional `card_variant` and `card_color_name` parameters (variant image, URL, availability, pricing, and title).
- `dawn/dawn-15.3.0/snippets/price.liquid` — Updated pricing display support for variant-level card rendering.
- `products_export.csv` — Sample product catalog CSV with Size/Color variants.
- `serve_dawn_preview.py` — Standalone Python preview server for inspecting collection layouts locally without a live Shopify store.
- `pack_theme.py` — Utility script to package `dawn/dawn-15.3.0/` into an uploadable `dawn-with-variants.zip` theme archive.

## Local Preview

```bash
python serve_dawn_preview.py
```

Then open `http://127.0.0.1:8095/collections/show-color-variations` (or `/collections/standard` to compare with the default grid).

## Packaging for Shopify

```bash
python pack_theme.py
```

Upload the generated `dawn-with-variants.zip` via **Online Store > Themes > Add theme > Upload zip file**.
