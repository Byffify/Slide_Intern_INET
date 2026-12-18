"""Export the main deck, index-v1.html, to inet-portfolio-v1.pdf and save a PNG of every slide in shots/v1/.
    python export_pdf.py
    python export_pdf.py index.html inet-portfolio.pdf shots      (any other deck)

The PDF is printed by Chrome, so text stays vector (sharp at any zoom) and images keep
their original resolution instead of being re-rasterised into one JPEG per page.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ARGS = sys.argv[1:4] if len(sys.argv) == 4 else ['index-v1.html', 'inet-portfolio-v1.pdf', 'shots/v1']
DECK, OUT, SHOTS = (ROOT / a for a in ARGS)

PRINT_CSS = """
@page { size: 1920px 1080px; margin: 0; }
html, body { height: auto !important; overflow: visible !important; background: #fff !important; }
#stage { position: static !important; transform: none !important; width: 1920px !important; height: auto !important; }
.slide { position: relative !important; inset: auto !important; width: 1920px; height: 1080px; opacity: 1 !important; visibility: visible !important;
         transition: none !important; break-after: page; page-break-after: always; overflow: hidden; }
.slide:last-child { break-after: auto; page-break-after: auto; }
.main { animation: none !important; }
"""


def main():
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')

        # PNG previews (used to review each slide as an image)
        page = browser.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        page.goto(DECK.as_uri())
        page.evaluate('document.fonts.ready')
        total = page.evaluate('document.querySelectorAll(".slide").length')
        for i in range(total):
            page.evaluate(f'goSlide({i})')
            page.wait_for_timeout(900)
            page.screenshot(path=str(SHOTS / f'slide-{i + 1}.png'))
        page.close()

        # Vector PDF
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        page.goto(DECK.as_uri())
        page.evaluate('document.fonts.ready')
        page.evaluate("document.documentElement.classList.add('still')")
        page.add_style_tag(content=PRINT_CSS)
        page.wait_for_timeout(800)
        page.pdf(path=str(OUT), width='1920px', height='1080px', print_background=True,
                 margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'}, prefer_css_page_size=True)
        browser.close()
    print(f'wrote {OUT} ({total} pages)')


if __name__ == '__main__':
    main()
