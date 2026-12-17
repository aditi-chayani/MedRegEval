"""Medical image input and output."""

from medregeval.io.image_io import (
    get_metadata,
    image_to_array,
    read_image,
    write_image,
)

__all__ = [
    "get_metadata",
    "image_to_array",
    "read_image",
    "write_image",
]
