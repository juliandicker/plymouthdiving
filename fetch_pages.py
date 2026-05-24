#!/usr/bin/env python3
"""
fetch_pages.py
--------------
Playwright-based scraper: renders pages with headless Chromium, saves PDFs,
and downloads content images for offline data extraction.

Requirements:
    pip install playwright
    playwright install chromium

Usage:
    python fetch_pages.py --site divernet
    python fetch_pages.py --site wrecksite
    python fetch_pages.py --site divernet --urls my-subset.txt
    python fetch_pages.py --site generic --urls new-sources-urls.txt
"""

import argparse
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except ImportError:
    print("Missing dependencies. Run:")
    print("    pip install playwright")
    print("    playwright install chromium")
    sys.exit(1)


# ── Ad network domain blacklist ────────────────────────────────────────────────

AD_DOMAINS = frozenset({
    "doubleclick.net",
    "googlesyndication.com",
    "outbrain.com",
    "taboola.com",
    "amazon-adsystem.com",
    "googleadservices.com",
    "adnxs.com",
    "pubmatic.com",
    "rubiconproject.com",
    "openx.net",
})


# ── Site configs ───────────────────────────────────────────────────────────────

SITE_CONFIGS = {
    "divernet": {
        # Elementor-built WordPress site. The post body lives inside <main>, not <article>.
        # <article> is reused for sidebar "related posts" cards and would miss the wreck image.
        "content_selector": "main",
        "upload_path_hint": "/wp-content/uploads/",
        "default_urls_file": "divernet-urls.txt",
    },
    "wrecksite": {
        # ASP.NET WebForms site; ContentPlaceHolder1_Panel1 is the standard wreck data
        # panel. If that ID ever changes, the .container fallback keeps things working.
        # Verify against actual page source if the selector stops matching.
        "content_selector": "#ctl00_ContentPlaceHolder1_Panel1, #main, .container",
        "upload_path_hint": "/images/",
        "default_urls_file": "wrecksite-urls.txt",
    },
    "psd": {
        # Plymouth Sound Divers — standard WordPress theme, .entry-content is the post body.
        # Images are intentionally small on many pages (240–576px), so lower the width floor.
        "content_selector": ".entry-content",
        "upload_path_hint": "/wp-content/uploads/",
        "default_urls_file": "psd-urls.txt",
        "min_image_width": 200,
    },
    "generic": {
        "content_selector": "main, article, .content, #content",
        "upload_path_hint": "",   # no path filter — rely on size/domain checks only
        "default_urls_file": "new-sources-urls.txt",
    },
}


# ── JavaScript run inside the page to collect image metadata ──────────────────

_JS_EXTRACT_IMAGES = """
([selector]) => {
    const containers = Array.from(document.querySelectorAll(selector));
    // Fall back to full body if selector matches nothing
    const pool = containers.length ? containers : [document.body];
    const seen = new Set();
    const imgs = [];
    pool.forEach(container => {
        container.querySelectorAll('img').forEach(img => {
            const src = img.currentSrc || img.src || '';
            if (!src || seen.has(src)) return;
            seen.add(src);
            const rect = img.getBoundingClientRect();
            // naturalWidth handles images below the fold that haven't been painted yet
            const w = rect.width > 0 ? rect.width : (img.naturalWidth || img.width || 0);
            imgs.push({ src, width: w });
        });
    });
    return imgs;
}
"""


# ── URL / path helpers ─────────────────────────────────────────────────────────

def load_urls(path: str) -> list[str]:
    """Read URL list file, skipping blank lines and lines beginning with #."""
    urls = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)
    return urls


def url_to_slug(url: str) -> str:
    """Derive a filesystem-safe slug from a URL."""
    parsed = urllib.parse.urlparse(url)
    segment = parsed.path.rstrip("/").split("/")[-1] if parsed.path else ""
    # Always append query string when present — it often carries the unique page ID.
    # Without this, wreck.aspx?574 and wreck.aspx?77416 both collapse to "wreck-aspx".
    if parsed.query:
        segment = (segment + "-" + parsed.query).strip("-")
    if not segment:
        segment = parsed.path.strip("/").replace("/", "-").replace(".", "-") or "page"
    segment = re.sub(r"[^\w\-]", "-", segment)
    segment = re.sub(r"-+", "-", segment).strip("-")
    return segment or "page"


def filename_from_src(src: str) -> str:
    """Extract the original filename from an image URL, stripping query strings."""
    return urllib.parse.urlparse(src).path.split("/")[-1].split("?")[0]


def is_ad_url(src: str) -> bool:
    try:
        host = urllib.parse.urlparse(src).netloc.lower()
        return any(host == d or host.endswith("." + d) for d in AD_DOMAINS)
    except Exception:
        return False


def is_jpg(src: str) -> bool:
    path = urllib.parse.urlparse(src).path.lower().split("?")[0]
    return path.endswith(".jpg") or path.endswith(".jpeg")


# ── Playwright route handler ───────────────────────────────────────────────────

def make_ad_blocker():
    """Return a Playwright route handler that aborts requests to ad domains."""
    def handler(route):
        try:
            host = urllib.parse.urlparse(route.request.url).netloc.lower()
            if any(host == d or host.endswith("." + d) for d in AD_DOMAINS):
                route.abort()
                return
        except Exception:
            pass
        try:
            route.continue_()
        except Exception:
            pass
    return handler


# ── Core page scraper ──────────────────────────────────────────────────────────

def scrape_page(page, url: str, site: str, config: dict, base_dir: Path) -> dict:
    """Navigate to url, save a PDF, and download qualifying content images."""
    slug = url_to_slug(url)
    pdf_path = base_dir / "pdfs" / site / f"{slug}.pdf"
    img_dir = base_dir / "images" / site / slug

    result = {
        "url": url,
        "slug": slug,
        "pdf_path": str(pdf_path),
        "images_downloaded": 0,
        "error": None,
    }

    # ── Navigate ───────────────────────────────────────────────────────────
    try:
        page.goto(url, wait_until="networkidle", timeout=60_000)
    except PWTimeout:
        # networkidle timeout is common on pages with persistent connections;
        # the main content is usually done, so proceed rather than abort.
        print("    [warn] networkidle timeout — proceeding with current page state")
    except Exception as e:
        result["error"] = f"Navigation failed: {e}"
        return result

    # ── Save PDF ───────────────────────────────────────────────────────────
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        page.pdf(path=str(pdf_path), format="A4", print_background=True)
    except Exception as e:
        result["error"] = f"PDF save failed: {e}"
        return result

    # ── Collect and download images ────────────────────────────────────────
    selector = config["content_selector"]
    upload_hint = config["upload_path_hint"]
    min_width = config.get("min_image_width", 400)

    try:
        raw_imgs = page.evaluate(_JS_EXTRACT_IMAGES, [selector])
    except Exception as e:
        print(f"    [warn] Image extraction JS failed: {e}")
        raw_imgs = []

    img_dir.mkdir(parents=True, exist_ok=True)

    for img in raw_imgs:
        src = img.get("src", "")
        width = img.get("width", 0)

        # All of these must pass
        if not src:
            continue
        if is_ad_url(src):
            continue
        if width < min_width:
            continue
        if not is_jpg(src):
            continue
        if upload_hint and upload_hint not in src:
            continue

        # Resolve relative URLs
        if not src.startswith("http"):
            src = urllib.parse.urljoin(url, src)

        fname = filename_from_src(src)
        if not fname:
            continue

        dest = img_dir / fname
        if dest.exists():
            result["images_downloaded"] += 1
            continue

        try:
            req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                dest.write_bytes(resp.read())
            result["images_downloaded"] += 1
        except Exception as e:
            print(f"    [warn] Could not download {fname}: {e}")

    return result


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Playwright scraper: saves PDFs and images for offline data extraction.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--site", default="generic", choices=list(SITE_CONFIGS),
        help="Site configuration to use (default: generic)",
    )
    parser.add_argument(
        "--urls", default=None,
        help="URL list file (overrides the site's default filename)",
    )
    parser.add_argument(
        "--delay", type=float, default=2.0,
        help="Seconds to wait between requests (default: 2)",
    )
    args = parser.parse_args()

    config = SITE_CONFIGS[args.site]
    urls_file = args.urls or config["default_urls_file"]

    try:
        urls = load_urls(urls_file)
    except FileNotFoundError:
        print(f"Error: URL file not found: {urls_file}", file=sys.stderr)
        sys.exit(1)

    if not urls:
        print(f"No URLs found in {urls_file} (all lines are comments or blank)")
        sys.exit(0)

    base_dir = Path(__file__).parent
    total = len(urls)

    print(f"Site  : {args.site}")
    print(f"Config: selector={config['content_selector']!r}  "
          f"hint={config['upload_path_hint']!r}")
    print(f"URLs  : {urls_file} — {total} URL(s)")
    print(f"Delay : {args.delay}s")
    print(f"PDFs  : pdfs/{args.site}/")
    print(f"Images: images/{args.site}/{{slug}}/")
    print()

    errors: list[tuple[str, str]] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
        )
        page = ctx.new_page()
        page.route("**/*", make_ad_blocker())

        for i, url in enumerate(urls, 1):
            print(f"[{i:3}/{total}] {url}")
            r = scrape_page(page, url, args.site, config, base_dir)
            if r["error"]:
                print(f"          ERROR: {r['error']}")
                errors.append((url, r["error"]))
            else:
                slug_display = r["slug"][:50] + "…" if len(r["slug"]) > 50 else r["slug"]
                print(f"          PDF -> {slug_display}.pdf | {r['images_downloaded']} image(s)")
            if i < total:
                time.sleep(args.delay)

        page.close()
        ctx.close()
        browser.close()

    print()
    print(f"Done: {total - len(errors)}/{total} pages OK, {len(errors)} error(s)")
    if errors:
        print("\nErrors:")
        for url, err in errors:
            print(f"  {url}")
            print(f"    {err}")


if __name__ == "__main__":
    main()
