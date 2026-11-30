"""
Make the QR codes for the poster and other channels once the demo has its real link.

    python tools/make_qr.py https://release-board.streamlit.app --src poster
    -> qr-poster.svg (vector, for print) and qr-poster.png (1200 px)

Then replace the placeholder QR on the poster (Design canvas: select the QR image > Replace,
and delete the red PLACEHOLDER ribbon).
"""
import argparse
import segno  # pip install segno

ap = argparse.ArgumentParser()
ap.add_argument("url")
ap.add_argument("--src", default="poster", help="channel tag added as ?src=...")
ap.add_argument("--out", default=None)
a = ap.parse_args()
link = f"{a.url.rstrip('/')}/?src={a.src}"
qr = segno.make(link, error="q")
stem = a.out or f"qr-{a.src}"
qr.save(f"{stem}.svg", scale=10, border=4, dark="#0E1A2B", light="#FFFFFF", xmldecl=False)
qr.save(f"{stem}.png", scale=max(1, 1200 // qr.symbol_size(border=4)[0]), border=4, dark="#0E1A2B", light="#FFFFFF")
print("QR for", link, "->", f"{stem}.svg", f"{stem}.png")
