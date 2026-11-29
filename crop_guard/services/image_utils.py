"""Image preprocessing, quality checks, and normalization for CropGuard."""

import hashlib
import io
from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageOps

MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
TARGET_LONGEST_SIDE = 1568
JPEG_QUALITY = 85
BLUR_THRESHOLD = 80.0
BRIGHTNESS_MIN = 35.0
BRIGHTNESS_MAX = 225.0


@dataclass
class ImageQualityAssessment:
    """Structured assessment of image quality and preprocessing result."""

    usable: bool
    issues: list[str] = field(default_factory=list)
    retake_tips: list[str] = field(default_factory=list)
    processed_bytes: bytes | None = None
    image_hash: str = ""
    width: int = 0
    height: int = 0
    blur_score: float = 0.0
    brightness_score: float = 0.0


def calculate_image_hash(image_bytes: bytes) -> str:
    """Calculate SHA-256 hash of image bytes for deduplication and indexing."""
    return hashlib.sha256(image_bytes).hexdigest()


def assess_and_preprocess_image(raw_bytes: bytes) -> ImageQualityAssessment:
    """Inspect image, check size, auto-rotate EXIF, resize, and assess blur and brightness."""
    # 1. Size check
    if len(raw_bytes) > MAX_IMAGE_SIZE_BYTES:
        return ImageQualityAssessment(
            usable=False,
            issues=["file_exceeds_10mb"],
            retake_tips=["Please send a photo smaller than 10MB."],
            image_hash=calculate_image_hash(raw_bytes[:1024]),
        )

    # 2. Open image with Pillow and check integrity
    try:
        pil_img = Image.open(io.BytesIO(raw_bytes))
        pil_img.verify()
        # Re-open after verify() as recommended by Pillow docs
        pil_img = Image.open(io.BytesIO(raw_bytes))
    except Exception:
        return ImageQualityAssessment(
            usable=False,
            issues=["corrupted_image"],
            retake_tips=["The image file appears corrupted or unreadable. Please capture and send a new photo."],
            image_hash=calculate_image_hash(raw_bytes[:512]),
        )

    # 3. EXIF auto-rotate
    try:
        pil_img = ImageOps.exif_transpose(pil_img)
    except Exception:
        pass

    # Ensure RGB mode
    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")

    width, height = pil_img.size

    # Check minimum dimensions
    if width < 120 or height < 120:
        return ImageQualityAssessment(
            usable=False,
            issues=["resolution_too_low"],
            retake_tips=["The image is too small to inspect plant symptoms clearly. Please take a closer photo."],
            image_hash=calculate_image_hash(raw_bytes),
            width=width,
            height=height,
        )

    # 4. Resize longest side to TARGET_LONGEST_SIDE if needed
    longest_side = max(width, height)
    if longest_side > TARGET_LONGEST_SIDE:
        scale = TARGET_LONGEST_SIDE / float(longest_side)
        new_width = int(round(width * scale))
        new_height = int(round(height * scale))
        pil_img = pil_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        width, height = new_width, new_height

    # Convert to numpy array for OpenCV quality checks
    np_img = np.array(pil_img)
    gray = cv2.cvtColor(np_img, cv2.COLOR_RGB2GRAY)

    # 5. Blur check using Laplacian variance
    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    # 6. Brightness check using mean intensity
    brightness_score = float(np.mean(gray))

    issues: list[str] = []
    retake_tips: list[str] = []
    usable = True

    if blur_score < BLUR_THRESHOLD:
        issues.append("image_is_too_blurry")
        retake_tips.append("Hold your phone steady or tap on the affected leaf to focus before taking the photo.")
        # If severely blurry (< 35), mark unusable
        if blur_score < 35.0:
            usable = False

    if brightness_score < BRIGHTNESS_MIN:
        issues.append("image_is_too_dark")
        retake_tips.append("The photo is too dark. Take the photo in good daylight or use a flashlight.")
        usable = False
    elif brightness_score > BRIGHTNESS_MAX:
        issues.append("image_is_too_bright")
        retake_tips.append("The photo is overexposed or washed out. Avoid direct camera flash or strong midday glare.")
        usable = False

    # 7. Encode processed image as JPEG quality 85
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    processed_bytes = buffer.getvalue()
    image_hash = calculate_image_hash(processed_bytes)

    return ImageQualityAssessment(
        usable=usable,
        issues=issues,
        retake_tips=retake_tips,
        processed_bytes=processed_bytes,
        image_hash=image_hash,
        width=width,
        height=height,
        blur_score=round(blur_score, 2),
        brightness_score=round(brightness_score, 2),
    )
