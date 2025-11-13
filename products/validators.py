# products/validators.py

from django.core.exceptions import ValidationError
from PIL import Image

def validate_instrument_image_size(image):
    """
    Checks that the image file size does not exceed 5MB.
    """
    max_size_mb = 5
    max_size_bytes = max_size_mb * 1024 * 1024
    if image.size > max_size_bytes:
        raise ValidationError(f"The image size should not exceed {max_size_mb} MB.")

def validate_instrument_image_dimensions(image):
    """
    Checks that the image dimensions (width/height) do not exceed 1600x1200 pixels.
    """
    try:
        img = Image.open(image)
        width, height = img.size
        # You can adjust these dimensions as needed
        max_width = 1600
        max_height = 1200
        if width > max_width or height > max_height:
            raise ValidationError(f"Image dimensions should not be larger than {max_width}x{max_height} pixels. (Current: {width}x{height})")
    except Exception:
        # Handle cases where the uploaded file is not a valid image
        raise ValidationError("Invalid image file.")

def validate_image_content_type(image):
    """
    Checks that the image file is either a JPEG or PNG.
    
    This function has been updated to handle cases where an existing file
    is being validated, which will not have a 'content_type' attribute.
    """
    # Only perform this validation on new file uploads.
    # An existing file from the database (ImageFieldFile) won't have a content_type.
    if hasattr(image, 'content_type'):
        allowed_content_types = ['image/jpeg', 'image/png']
        if image.content_type not in allowed_content_types:
            raise ValidationError("Only JPG and PNG format images are allowed.")