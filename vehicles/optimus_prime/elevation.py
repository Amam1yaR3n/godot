"""Bake surface elevation from the same faces and native rasterizer as the rolling art."""
from math import pi
import numpy as np
from PIL import Image

from vehicle_art import render_at_density


def elevation_sheet(model, size, path):
    width, height = size
    sheet = Image.new("L", (width, height * 8))
    y = np.arange(height)[:, None] - height // 2
    for heading in range(8):
        depths = []
        render_at_density(model, (heading-2)*pi/4, size, {}, 2, depth_out=depths)
        depth = np.array(depths).reshape(height, width)
        # Invert the game's orthographic projection. Store quarter-map-unit heights,
        # reserving zero for uncovered pixels, including gaps between the stacks.
        elevation = (.6 * depth - .8 * y) / 2
        values = np.where(depth > -1e7, np.clip(1 + np.rint(4*elevation), 1, 255), 0)
        sheet.paste(Image.fromarray(values.astype("uint8")), (0, heading*height))
    sheet.save(path)
