"""Bounded loopback-only Chromium load smoke; no external writes or user actions."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def origin(value):
    u = urlsplit(value)
    if u.scheme not in {"http", "https"} or u.hostname not in {"127.0.0.1", "localhost", "::1"} or u.username or u.password or not u.netloc:
        raise ValueError("URL must use explicit loopback HTTP(S), without credentials")
    return u.scheme, u.hostname, u.port or (443 if u.scheme == "https" else 80)


def config(raw):
    if not isinstance(raw, dict) or set(raw) != {"url", "viewports", "visible", "timeout_ms"}:
        raise ValueError("Expected url, viewports, visible, timeout_ms")
    url, widths, selectors, timeout = (raw[x] for x in ("url", "viewports", "visible", "timeout_ms"))
    if not isinstance(url, str) or len(url) > 2048 or urlsplit(url).fragment or urlsplit(url).query:
        raise ValueError("Invalid URL; query and fragment are not supported")
    origin(url)
    if not isinstance(widths, list) or not 1 <= len(widths) <= 8 or any(type(w) is not int or not 240 <= w <= 1920 for w in widths) or len(set(widths)) != len(widths):
        raise ValueError("Use 1–8 unique integer widths, 240–1920")
    if not isinstance(selectors, list) or not 1 <= len(selectors) <= 12 or any(not isinstance(s, str) or not 1 <= len(s) <= 200 for s in selectors):
        raise ValueError("Use 1–12 explicit selectors")
    if type(timeout) is not int or not 1000 <= timeout <= 10000:
        raise ValueError("timeout_ms must be 1000–10000")
    return raw


def same_origin(candidate, target):
    try:
        return origin(candidate) == target
    except ValueError:
        return False


def run(cfg, out, chromium=None):
    from playwright.sync_api import sync_playwright, expect, Error
    target = origin(cfg["url"])
    out.mkdir(parents=False, exist_ok=False)
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, **({"executable_path": chromium} if chromium else {}))
        try:
            for width in cfg["viewports"]:
                problems = []
                blocked = [0]
                ctx = browser.new_context(viewport={"width": width, "height": 850}, service_workers="block")
                def route(r):
                    if same_origin(r.request.url, target) and r.request.method in {"GET", "HEAD"}:
                        r.continue_()
                    else:
                        blocked[0] += 1
                        r.abort()
                ctx.route("**/*", route)
                page = ctx.new_page()
                page.set_default_timeout(cfg["timeout_ms"])
                # Do not record arbitrary console strings or network URLs.
                page.on("pageerror", lambda _: problems.append("page-error"))
                page.on("console", lambda m: problems.append("console-error") if m.type == "error" else None)
                page.on("response", lambda r: problems.append(f"http-{r.status}") if r.status >= 400 else None)
                page.on("requestfailed", lambda _: problems.append("request-failed"))
                try:
                    response = page.goto(cfg["url"], wait_until="domcontentloaded", timeout=cfg["timeout_ms"])
                    if response is None or response.status >= 400 or not same_origin(page.url, target):
                        problems.append("navigation-failed")
                    for idx, selector in enumerate(cfg["visible"]):
                        try:
                            expect(page.locator(selector)).to_be_visible(timeout=cfg["timeout_ms"])
                        except (AssertionError, Error):
                            problems.append(f"selector-{idx+1}-not-visible-or-ambiguous")
                    if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                        problems.append("horizontal-overflow")
                    if page.evaluate("Array.from(document.images).some(i => i.complete && i.naturalWidth===0 && !!i.currentSrc)"):
                        problems.append("broken-image")
                    page.screenshot(path=str(out / f"viewport-{width}.png"), timeout=cfg["timeout_ms"])
                except Error:
                    problems.append("browser-check-error")
                finally:
                    ctx.close()
                results.append({"width": width, "ok": not problems and blocked[0] == 0, "issues": sorted(set(problems)), "blocked_requests": blocked[0]})
        finally:
            browser.close()
    return {"ok": all(x["ok"] for x in results), "scope": "isolated local Chromium load smoke; no interactions or real-device certification", "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--chromium", help="Explicit installed Chromium path")
    args = parser.parse_args()
    try:
        if args.config.stat().st_size > 32768:
            raise ValueError("Configuration too large")
        cfg = config(json.loads(args.config.read_text(encoding="utf-8")))
        result = run(cfg, args.out, args.chromium)
    except (ValueError, OSError, ImportError):
        print("Invalid configuration, output path or missing runtime.", file=sys.stderr)
        return 2
    except Exception:
        print("Browser runtime failed; check installed Chromium and Playwright.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
