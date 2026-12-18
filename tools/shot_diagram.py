import sys
from playwright.sync_api import sync_playwright

svg_path, png_path = sys.argv[1], sys.argv[2]
svg = open(svg_path, encoding="utf-8").read()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(device_scale_factor=2)
    pg.set_content(f"<body style='margin:0;background:#fff'>{svg}</body>")
    pg.wait_for_timeout(300)
    pg.locator("svg").screenshot(path=png_path)
    b.close()
print("PNG written", png_path)