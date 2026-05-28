from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from photoai.domain.scoring import calculate_sharpness_score


def create_checkerboard(path: Path, size=(256, 256), tile=8):
    w, h = size
    board = np.zeros((h, w), dtype=np.uint8)
    t = tile
    for y in range(0, h, t):
        for x in range(0, w, t):
            if ((x // t) + (y // t)) % 2 == 0:
                board[y : y + t, x : x + t] = 255
    Image.fromarray(board).convert("RGB").save(path)


def test_sharpness_score_sharp_vs_blurry(tmp_path: Path) -> None:
    sharp = tmp_path / "sharp.png"
    blurry = tmp_path / "blurry.png"

    create_checkerboard(sharp, size=(512, 512), tile=8)
    img = Image.open(sharp)
    img_blur = img.filter(ImageFilter.GaussianBlur(radius=5))
    img_blur.save(blurry)

    sharp_score = calculate_sharpness_score(sharp)
    blurry_score = calculate_sharpness_score(blurry)

    assert 0.0 <= sharp_score <= 1.0
    assert 0.0 <= blurry_score <= 1.0
    assert sharp_score > blurry_score
