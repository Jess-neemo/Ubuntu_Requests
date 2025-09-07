# image_fetcher.py
# Ubuntu-Inspired Image Fetcher
# "I am because we are" — A tool to mindfully connect with the global web community

import requests
import os
from urllib.parse import urlparse
import hashlib
from pathlib import Path

def get_filename_from_url(url):
    """Extract a clean filename from the URL path."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    # Ensure we have a valid filename
    if not filename or '.' not in filename:
        # Try to get file type from Content-Type header later, default to .jpg
        return None
    return filename.strip()

def get_file_extension(content_type):
    """Map common Content-Type headers to file extensions."""
    extensions = {
        'image/jpeg': '.jpg',
        'image/jpg': '.jpg',
        'image/png': '.png',
        'image/gif': '.gif',
        'image/webp': '.webp',
        'image/bmp': '.bmp',
        'image/tiff': '.tiff'
    }
    return extensions.get(content_type.lower().strip(), '.jpg')

def generate_unique_filename(directory, base_name):
    """Generate a unique filename if a file with the same name exists."""
    counter = 1
    name_only, ext = os.path.splitext(base_name)
    new_name = base_name
    filepath = Path(directory) / new_name
    while filepath.exists():
        new_name = f"{name_only}_{counter}{ext}"
        filepath = Path(directory) / new_name
        counter += 1
    return new_name

def calculate_file_hash(filepath):
    """Calculate SHA-256 hash of a file to detect duplicates."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def is_duplicate_image(save_path, image_content):
    """Check if the image is already downloaded by comparing hashes."""
    if not os.path.exists(save_path):
        return False

    new_hash = hashlib.sha256(image_content).hexdigest()
    existing_hash = calculate_file_hash(save_path)

    return new_hash == existing_hash

def fetch_image(url, timeout=10):
    """Fetch and save a single image from a URL with safety checks."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=timeout, stream=True)
        response.raise_for_status()

        # Safety check: ensure content is an image
        content_type = response.headers.get('Content-Type', '')
        if not content_type.startswith('image/'):
            print(f"✗ Invalid content type: {content_type} (not an image)")
            return False

        # Create directory
        os.makedirs("Fetched_Images", exist_ok=True)

        # Determine filename
        filename = get_filename_from_url(url)
        if not filename:
            ext = get_file_extension(content_type)
            filename = f"image_{hashlib.md5(url.encode()).hexdigest()[:8]}{ext}"

        # Generate safe, unique filename
        filepath = Path("Fetched_Images") / filename
        final_filename = generate_unique_filename("Fetched_Images", filename)
        final_filepath = Path("Fetched_Images") / final_filename

        # Read content once
        image_content = response.content

        # Check for duplicate content
        if is_duplicate_image(final_filepath, image_content):
            print(f"✓ Skipped duplicate: {final_filename} (already exists)")
            return True

        # Save image in binary mode
        with open(final_filepath, 'wb') as f:
            f.write(image_content)

        print(f"✓ Successfully fetched: {final_filename}")
        print(f"✓ Image saved to {final_filepath}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error for {url}: {e}")
        return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    print("Enter image URLs (one per line). Press Enter on empty line to finish:")
    urls = []
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)

    if not urls:
        print("No URLs provided. Exiting.")
        return

    success_count = 0
    for url in urls:
        if fetch_image(url):
            success_count += 1

    print(f"\nFetched {success_count}/{len(urls)} images.")
    print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()