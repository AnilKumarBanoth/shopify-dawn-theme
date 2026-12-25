import csv
import os
import re
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse

PORT = 8095
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "dawn", "dawn-15.3.0", "assets")
CSV_PATH = os.path.join(BASE_DIR, "products_export.csv")

IMAGES_DIR = os.path.join(BASE_DIR, "images")

def parse_products():
    products_map = {}
    with open(CSV_PATH, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = row.get('Handle')
            if not handle:
                continue
            if handle not in products_map:
                products_map[handle] = {
                    'handle': handle,
                    'title': row.get('Title', ''),
                    'vendor': row.get('Vendor', ''),
                    'image': '/images/white.jpg',
                    'variants': [],
                    'options': [row.get('Option1 Name'), row.get('Option2 Name'), row.get('Option3 Name')]
                }
            if row.get('Title') and not products_map[handle]['title']:
                products_map[handle]['title'] = row.get('Title')
            
            color_val = (row.get('Option2 Value') or '').strip().lower()
            if color_val in ['white', 'green', 'blue', 'red']:
                variant_image = f"/images/{color_val}.jpg"
            else:
                variant_image = '/images/white.jpg'

            variant = {
                'id': row.get('Variant SKU') or f"var_{len(products_map[handle]['variants'])+1}",
                'title': row.get('Option1 Value', '') + (' / ' + row.get('Option2 Value', '') if row.get('Option2 Value') else ''),
                'price': row.get('Variant Price', '0.00'),
                'compare_at_price': row.get('Variant Compare At Price', ''),
                'image': variant_image,
                'opt1': row.get('Option1 Value', ''),
                'opt2': row.get('Option2 Value', ''),
                'opt3': row.get('Option3 Value', '')
            }
            products_map[handle]['variants'].append(variant)
    return list(products_map.values())

def render_card(title, price, compare_at_price, image_url, link_url, color_tag=None):
    compare_html = f'<s class="price-item price-item--regular" style="margin-right: 8px; color: #777;">${compare_at_price}</s>' if compare_at_price else ''
    return f"""
    <li class="grid__item">
      <div class="card-wrapper product-card-wrapper underline-links-hover">
        <div class="card card--standard card--media">
          <div class="card__inner color-scheme-2 gradient">
            <div class="card__media">
              <div class="media media--transparent media--hover-effect">
                <img src="{image_url}" alt="{title}" loading="lazy" width="533" height="666">
              </div>
            </div>
          </div>
          <div class="card__content">
            <div class="card__information">
              <h3 class="card__heading h5">
                <a href="{link_url}" class="full-unstyled-link">
                  {title}
                </a>
              </h3>
              <div class="card-information">
                <div class="price">
                  <div class="price__container">
                    <div class="price__regular">
                      {compare_html}
                      <span class="price-item price-item--regular" style="font-weight: 600;">
                        ${price} USD
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </li>
    """

def generate_html(with_variants=True):
    products = parse_products()
    cards_html = ""
    
    if with_variants:
        # Our custom template logic: show color variations as individual products
        for p in products:
            # Check for color option
            color_index = -1
            for idx, opt_name in enumerate(p['options']):
                if opt_name and opt_name.strip().lower() in ['color', 'colour']:
                    color_index = idx + 1
                    break
            
            if color_index != -1:
                seen_colors = set()
                for v in p['variants']:
                    c_val = v[f'opt{color_index}']
                    if c_val and c_val not in seen_colors:
                        seen_colors.add(c_val)
                        card_title = f"{p['title']} - {c_val}"
                        link = f"/products/{p['handle']}?variant={v['id']}"
                        cards_html += render_card(card_title, v['price'], v['compare_at_price'], v['image'], link, c_val)
            else:
                first_v = p['variants'][0] if p['variants'] else {'price': '0.00', 'compare_at_price': '', 'image': p['image'], 'id': ''}
                link = f"/products/{p['handle']}"
                cards_html += render_card(p['title'], first_v['price'], first_v['compare_at_price'], first_v['image'], link)
    else:
        # Standard template logic: 1 product card per product
        for p in products:
            first_v = p['variants'][0] if p['variants'] else {'price': '0.00', 'compare_at_price': '', 'image': p['image'], 'id': ''}
            link = f"/products/{p['handle']}"
            cards_html += render_card(p['title'], first_v['price'], first_v['compare_at_price'], first_v['image'], link)

    active_with = 'style="font-weight: bold; background: #000; color: #fff; padding: 6px 14px; border-radius: 4px; text-decoration: none;"' if with_variants else 'style="padding: 6px 14px; text-decoration: none; color: #333;"'
    active_std = 'style="font-weight: bold; background: #000; color: #fff; padding: 6px 14px; border-radius: 4px; text-decoration: none;"' if not with_variants else 'style="padding: 6px 14px; text-decoration: none; color: #333;"'
    title = "Show Color Variations (collection.with-variants.liquid)" if with_variants else "Standard Collection (collection.json)"

    return f"""<!doctype html>
<html class="no-js" lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title} – Dawn 15.3.0 Live Preview</title>
  <link rel="stylesheet" href="/assets/base.css">
  <link rel="stylesheet" href="/assets/component-card.css">
  <link rel="stylesheet" href="/assets/component-price.css">
  <link rel="stylesheet" href="/assets/template-collection.css">
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      margin: 0;
      background: #fafafa;
      color: #121212;
    }}
    .announcement-bar {{
      background: #121212;
      color: #fff;
      text-align: center;
      padding: 10px;
      font-size: 13px;
      letter-spacing: 0.5px;
    }}
    .demo-nav {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 40px;
      background: #fff;
      border-bottom: 1px solid #e5e5e5;
    }}
    .store-logo {{
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
    }}
    .template-switcher {{
      display: flex;
      gap: 12px;
      align-items: center;
      font-size: 14px;
    }}
    .collection-header {{
      text-align: center;
      padding: 50px 20px 30px;
      background: #fff;
    }}
    .collection-header h1 {{
      font-size: 38px;
      margin: 0 0 10px;
      font-weight: 400;
      letter-spacing: -0.5px;
    }}
    .collection-header p {{
      color: #666;
      font-size: 15px;
      max-width: 600px;
      margin: 0 auto;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 24px;
      list-style: none;
      padding: 0;
      margin: 0;
    }}
    @media (max-width: 990px) {{
      .grid {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    @media (max-width: 600px) {{
      .grid {{ grid-template-columns: 1fr; }}
    }}
    .card {{
      background: #fff;
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 2px 10px rgba(0,0,0,0.04);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
      display: flex;
      flex-direction: column;
    }}
    .card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 8px 24px rgba(0,0,0,0.09);
    }}
    .card__inner {{
      position: relative;
      width: 100%;
      background: #f4f4f4;
      aspect-ratio: 4/5;
      overflow: hidden;
    }}
    .card__media,
    .media {{
      position: absolute !important;
      top: 0 !important;
      left: 0 !important;
      width: 100% !important;
      height: 100% !important;
    }}
    .card__media img,
    .media img {{
      position: absolute !important;
      top: 0 !important;
      left: 0 !important;
      width: 100% !important;
      height: 100% !important;
      object-fit: cover !important;
      display: block !important;
      opacity: 1 !important;
      visibility: visible !important;
      transition: transform 0.3s ease;
    }}
    .card:hover .card__media img {{
      transform: scale(1.04);
    }}
    .card__content {{
      padding: 16px;
      display: flex;
      flex-direction: column;
      flex-grow: 1;
    }}
    .card__heading {{
      font-size: 15px;
      margin: 0 0 8px;
      line-height: 1.35;
      font-weight: 500;
    }}
    .card__heading a {{
      color: inherit;
      text-decoration: none;
    }}
    .card__heading a:hover {{
      text-decoration: underline;
    }}
    .price-item {{
      font-size: 15px;
    }}
    .page-width {{
      max-width: 1300px;
      margin: 0 auto;
      padding: 40px 24px 80px;
    }}
    .badge {{
      display: inline-block;
      padding: 3px 8px;
      background: #008060;
      color: #fff;
      font-size: 11px;
      font-weight: 600;
      border-radius: 3px;
      margin-bottom: 8px;
      text-transform: uppercase;
    }}
  </style>
</head>
<body>
  <div class="announcement-bar">
    Official Shopify Dawn 15.3.0 &bull; Coalition Technologies Skill Test Preview Server
  </div>

  <header class="demo-nav">
    <div class="store-logo">Dawn Store</div>
    <div class="template-switcher">
      <span style="color: #666; font-size: 13px;">View Template:</span>
      <a href="/collections/show-color-variations" {active_with}>collection.with-variants.liquid</a>
      <a href="/collections/standard" {active_std}>Standard Collection</a>
    </div>
  </header>

  <div class="collection-header">
    <div class="badge">Active Template: {"collection.with-variants.liquid" if with_variants else "collection.json"}</div>
    <h1>{"Show Color Variations" if with_variants else "Standard Collection"}</h1>
    <p>{"Every color variation is displayed as an individual product card linked directly to its specific variant URL and image." if with_variants else "Standard Shopify behavior showing only the primary product card."}</p>
  </div>

  <main class="page-width">
    <ul class="grid product-grid">
      {cards_html}
    </ul>
  </main>
</body>
</html>
"""

class RequestHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path.startswith("/assets/"):
            asset_filename = os.path.basename(path)
            asset_path = os.path.join(ASSETS_DIR, asset_filename)
            if os.path.exists(asset_path):
                self.send_response(200)
                if asset_filename.endswith(".css"):
                    self.send_header("Content-Type", "text/css")
                elif asset_filename.endswith(".js"):
                    self.send_header("Content-Type", "application/javascript")
                elif asset_filename.endswith(".svg"):
                    self.send_header("Content-Type", "image/svg+xml")
                self.end_headers()
                with open(asset_path, "rb") as f:
                    self.wfile.write(f.read())
                return

        if path.startswith("/images/"):
            image_filename = os.path.basename(path)
            image_path = os.path.join(IMAGES_DIR, image_filename)
            if os.path.exists(image_path):
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.end_headers()
                with open(image_path, "rb") as f:
                    self.wfile.write(f.read())
                return

        if path in ["/", "/collections/show-color-variations"]:
            html = generate_html(with_variants=True)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
            return

        if path == "/collections/standard":
            html = generate_html(with_variants=False)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
            return

        # Fallback
        self.send_response(302)
        self.send_header("Location", "/collections/show-color-variations")
        self.end_headers()

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', PORT), RequestHandler)
    print(f"Dawn Theme Preview Server running at http://127.0.0.1:{PORT}/collections/show-color-variations")
    server.serve_forever()
