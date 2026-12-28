"""Real example: python examples/draw_photo.py input.jpg drawing.png."""
import sys
from komizhq import draw_image
if len(sys.argv)!=3:
    raise SystemExit("Usage: python examples/draw_photo.py input.jpg drawing.png")
print(draw_image(sys.argv[1],sys.argv[2],brush_precision=45,brush_oiliness=55,
                 masks=["oil"],mask_strength=45).to_dict())
