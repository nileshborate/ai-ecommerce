"""Episode 050: check that an upload is REALLY an image, and make it safe to publish.
 
Never trust the file name or the Content-Type header: both are chosen by the client.
"photo.jpg" can be a program. So we open the bytes with Pillow and ask it what they are.
"""
from dataclasses import dataclass
from io import BytesIO
 
from PIL import Image, ImageOps, UnidentifiedImageError
 
# Only these. No GIF (animations), no SVG (can contain JavaScript!), no HEIC for now.
ALLOWED = {"JPEG": ("jpg", "image/jpeg"), "PNG": ("png", "image/png"), "WEBP": ("webp", "image/webp")}
 
 
class ImageError(ValueError):
    """The bytes are not an image we accept. The message is safe to show to the user."""
 
 
@dataclass
class CleanImage:
    data: bytes
    extension: str
    content_type: str
    width: int
    height: int
 
 
def clean_image(raw: bytes, max_pixels: int) -> CleanImage:
    Image.MAX_IMAGE_PIXELS = max_pixels   # Pillow refuses bigger images (decompression bombs)
    try:
        with Image.open(BytesIO(raw)) as probe:
            probe.verify()                # reads the whole file: broken or fake → exception
        image = Image.open(BytesIO(raw))  # verify() uses the file up: open it again
        image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ImageError("The file is not a valid image") from exc
 
    if image.format not in ALLOWED:
        raise ImageError("Only JPEG, PNG and WebP photos are allowed")
    if image.width * image.height > max_pixels:
        raise ImageError("The photo has too many pixels")
    extension, content_type = ALLOWED[image.format]
 
    # Phone photos carry EXIF data: camera, date, and often the GPS LOCATION of the customer's
    # home. Saving the pixels again WITHOUT the metadata removes it. exif_transpose first
    # turns the picture the right way up (phones store "rotate 90°" in EXIF).
    fmt = image.format
    image = ImageOps.exif_transpose(image)
    if fmt == "JPEG" and image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    out = BytesIO()
    image.save(out, format=fmt, quality=90) if fmt != "PNG" else image.save(out, format="PNG", optimize=True)
    return CleanImage(out.getvalue(), extension, content_type, image.width, image.height)