"""Other panel sizes.

The oasis/pw12 and pw2 originals are not resampled copies of the kindle-pw sheet: their sprite
pixels have hard edges. They match the same 1236x1648 CSS sheet drawn at device_scale_factor
s = min(tw/1236, th/1648) and centred (at a fractional offset) in a tw x th screen on black.
Measured on #025: oasis mean|d| 3.7, pw2 4.0 with the fractional centring (6.2 with a whole-pixel
offset), against 4.2 for kindle-pw itself."""
import math, os
from PIL import Image

W, H = 1236, 1648


def wrap(page, dx, dy):
    """Put the sheet in a black page, shifted by (dx, dy) CSS px."""
    page = page.replace('<body>', '<body style="margin:0;background:#000;width:100vw;height:100vh;overflow:visible"><div style="position:absolute;left:0;top:0;'
                        'width:%dpx;height:%dpx;transform:translate(%.4fpx,%.4fpx)">' % (W, H, dx, dy), 1)
    return page.replace('</body>', '</div></body>', 1)


def render_scaled(r, page, size, out, check_js):
    tw, th = size
    s = min(tw / W, th / H)
    vw, vh = tw / s, th / s
    im, rep = r.render(wrap(page, (vw - W) / 2, (vh - H) / 2), math.ceil(vw), math.ceil(vh), check_js=check_js, dsf=s)
    canvas = Image.new("L", (tw, th), 0)
    canvas.paste(im.crop((0, 0, min(tw, im.width), min(th, im.height))), (0, 0))
    if out:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        canvas.save(out, optimize=True)
    return canvas, rep
