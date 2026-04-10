"""
download_vendor.py — Download Bootstrap and jQuery to the local vendor folder.

Run this once before starting the app:
    python download_vendor.py

Why do we download these locally instead of linking to a CDN?
Because if the internet goes down (or the CDN is blocked), the app
would have no styles and JavaScript would break. Local files always work.

Files downloaded:
  - Bootstrap 5.3.2 CSS     -> app/static/vendor/bootstrap/css/bootstrap.min.css
  - Bootstrap 5.3.2 JS      -> app/static/vendor/bootstrap/js/bootstrap.bundle.min.js
  - jQuery 3.7.1             -> app/static/vendor/jquery/jquery.min.js
"""

import os
import urllib.request

# Base directory: the folder where this script lives (project root)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Each entry is a dict with the URL to download from and where to save it
FILES_TO_DOWNLOAD = [
    {
        "description": "Bootstrap 5.3.2 CSS",
        "url": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css",
        "destination": os.path.join(BASE_DIR, "app", "static", "vendor", "bootstrap", "css", "bootstrap.min.css"),
    },
    {
        "description": "Bootstrap 5.3.2 JS Bundle (includes Popper)",
        "url": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js",
        "destination": os.path.join(BASE_DIR, "app", "static", "vendor", "bootstrap", "js", "bootstrap.bundle.min.js"),
    },
    {
        "description": "jQuery 3.7.1",
        "url": "https://code.jquery.com/jquery-3.7.1.min.js",
        "destination": os.path.join(BASE_DIR, "app", "static", "vendor", "jquery", "jquery.min.js"),
    },
]


def download_file(description, url, destination):
    """
    Download a single file from a URL and save it to the destination path.
    Creates any missing folders automatically.

    Parameters:
        description (str): Human-readable name for the file (used in print output).
        url         (str): The full URL to download from.
        destination (str): The full file path to save to.
    """
    # Create the folder if it doesn't exist yet
    folder = os.path.dirname(destination)
    os.makedirs(folder, exist_ok=True)

    # Skip downloading if the file already exists
    if os.path.exists(destination):
        print(f"  [SKIP] {description} — already downloaded.")
        return

    print(f"  Downloading {description}...")
    try:
        urllib.request.urlretrieve(url, destination)
        file_size_kb = os.path.getsize(destination) // 1024
        print(f"  [OK]   Saved to {destination} ({file_size_kb} KB)")
    except Exception as error:
        print(f"  [ERROR] Failed to download {description}: {error}")


def main():
    print("=" * 55)
    print("  Downloading vendor assets for PlumbBros")
    print("=" * 55)

    for file_info in FILES_TO_DOWNLOAD:
        download_file(
            file_info["description"],
            file_info["url"],
            file_info["destination"],
        )

    print()
    print("Done! You can now run the app with:  python run.py")


if __name__ == "__main__":
    main()
