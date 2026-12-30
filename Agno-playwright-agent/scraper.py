"""Loads a page in headless Chromium and returns a compact snapshot of its UI."""
from functools import lru_cache
from urllib.parse import urlparse

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

# Collects visible elements only. Typed values are never read.
_EXTRACT_JS = """
() => {
  const visible = e => e.checkVisibility({visibilityProperty: true});
  const clean = s => (s || '').replace(/\\s+/g, ' ').trim().slice(0, 100);
  const pick = (selector, limit) =>
    [...document.querySelectorAll(selector)].filter(visible).slice(0, limit).map(e => {
      const item = {
        tag: e.tagName.toLowerCase(),
        type: e.getAttribute('type'),
        role: e.getAttribute('role'),
        text: clean(e.innerText),
        label: clean(e.labels && e.labels[0] && e.labels[0].innerText),
        aria_label: e.getAttribute('aria-label'),
        placeholder: e.getAttribute('placeholder'),
        name: e.getAttribute('name'),
        id: e.id,
        test_id: e.getAttribute('data-testid'),
        href: e.getAttribute('href'),
        required: e.required || null,
      };
      return Object.fromEntries(Object.entries(item).filter(([, v]) => v));
    });
  return {
    headings: pick('h1, h2, h3', 30),
    links: pick('a[href]', 60),
    buttons: pick('button, [role=button], input[type=submit], input[type=button]', 40),
    fields: pick('input:not([type=hidden]):not([type=submit]):not([type=button]), textarea, select', 40),
    forms: document.forms.length,
  };
}
"""


def normalize_url(url: str) -> str:
    url = url.strip()
    if "://" not in url:
        url = f"https://{url}"
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Not a valid http(s) URL: {url}")
    return url


@lru_cache(maxsize=16)
def scan_page(url: str) -> dict:
    """Return title, final URL, status and visible UI elements of a page."""
    url = normalize_url(url)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            response = page.goto(url, wait_until="domcontentloaded", timeout=45_000)
            try:
                page.wait_for_load_state("networkidle", timeout=8_000)
            except PlaywrightTimeout:
                pass  # Sites with constant background traffic never go idle.
            status = response.status if response else None
            if status and status >= 400:
                raise RuntimeError(f"{url} returned HTTP {status}")
            return {
                "url": page.url,
                "title": page.title(),
                "status": status,
                **page.evaluate(_EXTRACT_JS),
            }
        finally:
            browser.close()
