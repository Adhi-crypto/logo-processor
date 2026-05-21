import cv2
import numpy as np
from PIL import Image
import os


def load_image(file_path: str) -> np.ndarray:
    """Load image using OpenCV."""
    img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not load image from {file_path}")
    return img


def generate_grayscale(img: np.ndarray, output_path: str) -> None:
    """
    Convert image to grayscale.
    Handles both RGB and RGBA images.
    """
    if img.ndim == 2:
        # Already grayscale
        gray = img
    elif img.shape[2] == 4:
        # RGBA -> convert to RGB first, then grayscale
        bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    else:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    cv2.imwrite(output_path, gray)


def generate_border(img: np.ndarray, output_path: str) -> None:
    """
    Generate edge/border image using Canny edge detection.
    Output: white edges on black background.
    """
    if img.ndim == 2:
        gray = img
    elif img.shape[2] == 4:
        bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    else:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply slight blur to reduce noise before edge detection
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)

    # Canny edge detection
    edges = cv2.Canny(blurred, threshold1=30, threshold2=100)

    # Dilate edges slightly so they're visible and clean
    kernel = np.ones((2, 2), np.uint8)
    edges = cv2.dilate(edges, kernel, iterations=1)

    cv2.imwrite(output_path, edges)


def generate_silhouette(img: np.ndarray, output_path: str) -> None:
    """
    Generate a solid silhouette of the logo.
    - For images with transparency (RGBA): use alpha channel as mask
    - For images without transparency: threshold-based approach
    Output: solid black shape on white background.
    """
    height, width = img.shape[:2]

    if img.ndim == 3 and img.shape[2] == 4:
        # Use alpha channel to create silhouette
        alpha = img[:, :, 3]
        _, mask = cv2.threshold(alpha, 10, 255, cv2.THRESH_BINARY)
    else:
        # No transparency: convert to grayscale and threshold
        if img.ndim == 2:
            gray = img
        else:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Invert if background is white
        mean_val = np.mean(gray)
        if mean_val > 127:
            gray = cv2.bitwise_not(gray)

        _, mask = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)

    # Fill all contours to make it fully solid (no internal holes)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    solid_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.drawContours(solid_mask, contours, -1, 255, thickness=cv2.FILLED)

    # Black silhouette on white background
    silhouette = np.ones((height, width), dtype=np.uint8) * 255
    silhouette[solid_mask == 255] = 0

    cv2.imwrite(output_path, silhouette)


def process_image(input_path: str, output_dir: str) -> dict:
    """
    Run all 3 transformations on the input image.
    Returns dict with output file paths.
    """
    img = load_image(input_path)

    silhouette_path = os.path.join(output_dir, "silhouette.png")
    border_path = os.path.join(output_dir, "border.png")
    grayscale_path = os.path.join(output_dir, "grayscale.png")

    generate_grayscale(img, grayscale_path)
    generate_border(img, border_path)
    generate_silhouette(img, silhouette_path)

    return {
        "silhouette": silhouette_path,
        "border": border_path,
        "grayscale": grayscale_path,
    }
