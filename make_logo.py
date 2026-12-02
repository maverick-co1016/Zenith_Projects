"""Makes assets/logo.png (transparent, tightly cropped) and assets/favicon.png
from your square logo. Needs: brand/logo-square.jpeg"""

import os
import numpy as np
from PIL import Image

os.makedirs("assets", exist_ok=True)
src = Image.open("brand/logo-square.jpeg").convert("RGB")

# 1) Logo with transparent background, cropped tight to the artwork
px = np.asarray(src).astype(float)
dist = 255 - px.min(axis=2)                    # how far each pixel is from white
alpha = np.clip((dist - 6) / 24, 0, 1) * 255   # white -> transparent, soft edges
rgba = np.dstack([px, alpha]).astype("uint8")
logo = Image.fromarray(rgba, "RGBA")
box = logo.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
pad = 10
box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, logo.width), min(box[3] + pad, logo.height))
logo = logo.crop(box)
logo.thumbnail((700, 700))
logo.save("assets/logo.png", optimize=True)

# 2) Small icon for the browser tab: only the Z mark
S = src.width
mark = src.crop((int(S*320/1254), int(S*160/1254), int(S*880/1254), int(S*705/1254)))
mark.thumbnail((128, 128))
mark.save("assets/favicon.png")
print("Created assets/logo.png and assets/favicon.png", logo.size)



