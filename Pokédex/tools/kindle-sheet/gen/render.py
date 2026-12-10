"""Render HTML to an 8-bit greyscale PNG with Playwright Chromium at device_scale_factor 1."""
import io, os
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Renderer:
    def __init__(self):
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(args=["--font-render-hinting=none", "--disable-lcd-text"])
        self.pages = {}

    def page(self, w, h):
        key = (w, h)
        if key not in self.pages:
            ctx = self.browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            self.pages[key] = ctx.new_page()
        return self.pages[key]

    def page_dsf(self, w, h, dsf):
        """A page with a CSS viewport of w x h drawn at device_scale_factor dsf (other panel sizes)."""
        key = (w, h, dsf)
        if key not in self.pages:
            ctx = self.browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf)
            self.pages[key] = ctx.new_page()
        return self.pages[key]

    def render(self, html, w, h, out=None, html_path=None, check_js=None, dsf=1):
        p = self.page(w, h) if dsf == 1 else self.page_dsf(w, h, dsf)
        if html_path is None:
            html_path = os.path.join(ROOT, "tmp", "page_%d_%dx%d.html" % (os.getpid(), w, h))
        os.makedirs(os.path.dirname(html_path), exist_ok=True)
        with open(html_path, "w") as f:
            f.write(html)
        p.goto("file://" + html_path)
        p.evaluate("document.fonts.ready")
        p.wait_for_load_state("networkidle")
        p.evaluate("() => Promise.all(Array.from(document.images).map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })))")
        report = p.evaluate(check_js) if check_js else None
        png = p.screenshot(clip={"x": 0, "y": 0, "width": w, "height": h}, type="png")
        im = Image.open(io.BytesIO(png)).convert("L")
        if out:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            im.save(out, optimize=True)
        return im, report

    def close(self):
        self.browser.close()
        self.pw.stop()
