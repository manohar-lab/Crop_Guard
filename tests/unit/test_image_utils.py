"""Unit tests for Stage 3 - Image Preprocessing and Quality Assessment."""

import io

import numpy as np
from PIL import Image

from crop_guard.services.image_utils import (
    MAX_IMAGE_SIZE_BYTES,
    assess_and_preprocess_image,
    calculate_image_hash,
)


def create_test_image(
    width: int = 500,
    height: int = 500,
    color: tuple = (100, 150, 100),
    noisy: bool = True,
) -> bytes:
    """Helper to generate in-memory JPEG bytes."""
    if noisy:
        # Create patterned/textured image with high gradient variance
        arr = np.zeros((height, width, 3), dtype=np.uint8)
        arr[::4, :] = [200, 50, 50]
        arr[:, ::4] = [50, 200, 50]
        arr[1::4, 1::4] = [50, 50, 200]
        img = Image.fromarray(arr)
    else:
        img = Image.new("RGB", (width, height), color)

    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_valid_image_preprocessing():
    raw = create_test_image(width=800, height=600, noisy=True)
    assessment = assess_and_preprocess_image(raw)

    assert assessment.usable is True
    assert assessment.processed_bytes is not None
    assert assessment.width == 800
    assert assessment.height == 600
    assert assessment.image_hash != ""
    assert assessment.blur_score > 50.0


def test_resize_longest_side_if_exceeds_1568():
    raw = create_test_image(width=2000, height=1000, noisy=True)
    assessment = assess_and_preprocess_image(raw)

    assert assessment.usable is True
    assert assessment.width == 1568
    assert assessment.height == 784


def test_reject_oversized_file():
    huge_bytes = b"0" * (MAX_IMAGE_SIZE_BYTES + 500)
    assessment = assess_and_preprocess_image(huge_bytes)

    assert assessment.usable is False
    assert "file_exceeds_10mb" in assessment.issues


def test_corrupted_image():
    corrupted_bytes = b"NotAJpegOrPngImageAtAllRandomGarbage"
    assessment = assess_and_preprocess_image(corrupted_bytes)

    assert assessment.usable is False
    assert "corrupted_image" in assessment.issues


def test_blurry_image_detected():
    # Uniform color image has zero laplacian variance
    raw = create_test_image(width=400, height=400, color=(120, 120, 120), noisy=False)
    assessment = assess_and_preprocess_image(raw)

    assert "image_is_too_blurry" in assessment.issues
    assert assessment.usable is False


def test_dark_image_detected():
    # Very dark image
    raw = create_test_image(width=400, height=400, color=(10, 10, 10), noisy=False)
    assessment = assess_and_preprocess_image(raw)

    assert assessment.usable is False
    assert "image_is_too_dark" in assessment.issues


def test_bright_washed_out_image_detected():
    # Completely white/overexposed image
    raw = create_test_image(width=400, height=400, color=(250, 250, 250), noisy=False)
    assessment = assess_and_preprocess_image(raw)

    assert assessment.usable is False
    assert "image_is_too_bright" in assessment.issues


def test_image_hash_reproducibility():
    img_data = create_test_image(width=300, height=300, noisy=True)
    h1 = calculate_image_hash(img_data)
    h2 = calculate_image_hash(img_data)
    assert h1 == h2
    assert len(h1) == 64
