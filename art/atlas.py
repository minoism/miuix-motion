"""Pack the textures shared by the turntable, phone assembly and device shots."""

import numpy as np
from PIL import Image
from texture import ROOT, write_texture


def pack():
    atlas = Image.new("RGBA", (5664, 4048), "#f5f5f6")

    def place(filename, pos, size):
        with Image.open(ROOT / "scene" / filename) as sprite:
            if sprite.size != size:
                raise ValueError(f"{filename}: got {sprite.size}, expected {size}")
            atlas.paste(sprite.convert("RGBA"), pos)

    # These offsets and gutters must match player.metal, device.metal and assembly.metal.
    for i in range(4):
        place(f"covers/{i}.png", (8 + 1416 * i, 8), (1400, 1400))
    place("screens/phone.png", (8, 1440), (1200, 2592))
    place("screens/desktop.png", (1232, 1440), (2480, 1600))
    place("screens/tablet.png", (3736, 1440), (1520, 2000))

    write_texture("app", np.asarray(atlas))


if __name__ == "__main__":
    pack()
