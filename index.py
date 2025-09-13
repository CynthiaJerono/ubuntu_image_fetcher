import os
import requests
from urllib.parse import urlparse
from pathlib import Path

def create_directory():
    """Create Fetched_Images directory if it doesn't exist"""
    directory = "Fetched_Images"
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"Created directory: {directory}")
    return directory

def get_valid_urls():
    """Prompt user for URLs and validate them"""
    urls_input = input("Enter image URL(s), separated by commas if multiple: ").strip()
    
    if not urls_input:
        print("No URLs provided. Exiting.")
        return []
    
    urls = [url.strip() for url in urls_input.split(',')]
    valid_urls = []
    
    for url in urls:
        if not url:
            continue
            
        parsed = urlparse(url)
        if not all([parsed.scheme, parsed.netloc]):
            print(f"Invalid URL: {url}. Skipping.")
            continue
            
        valid_urls.append(url)
    
    return valid_urls

def get_filename_from_url(url, directory):
    """Extract filename from URL or generate one"""
    parsed = urlparse(url)
    path = parsed.path
    filename = os.path.basename(path)
    
    if not filename or '.' not in filename:
        # Generate a filename if we can't extract one
        import uuid
        filename = f"image_{uuid.uuid4().hex[:8]}.jpg"
    
    # Check for duplicates
    base, ext = os.path.splitext(filename)
    counter = 1
    original_filename = filename
    
    while os.path.exists(os.path.join(directory, filename)):
        filename = f"{base}_{counter}{ext}"
        counter += 1
    
    if original_filename != filename:
        print(f"File {original_filename} exists, saving as {filename}")
    
    return filename

def is_safe_to_download(url, headers):
    """Check if it's safe to download the content"""
    # Check Content-Type
    content_type = headers.get('Content-Type', '').lower()
    if not content_type.startswith('image/'):
        print(f"Warning: Content-Type is {content_type}, not an image. Skipping {url}")
        return False
    
    # Check Content-Length to avoid huge files
    content_length = headers.get('Content-Length')
    if content_length:
        size_mb = int(content_length) / (1024 * 1024)
        if size_mb > 10:  # Limit to 10MB
            print(f"Warning: File size is {size_mb:.2f}MB, which is too large. Skipping {url}")
            return False
    
    return True

def download_image(url, directory):
    """Download and save an image from a URL"""
    try:
        # Send HEAD request first to check headers
        head_response = requests.head(url, timeout=10, allow_redirects=True)
        head_response.raise_for_status()
        
        if not is_safe_to_download(url, head_response.headers):
            return False
        
        # Now download the actual content
        response = requests.get(url, timeout=30, stream=True)
        response.raise_for_status()
        
        filename = get_filename_from_url(url, directory)
        filepath = os.path.join(directory, filename)
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Successfully downloaded: {filename}")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"Error downloading {url}: {str(e)}")
        return False
    except Exception as e:
        print(f"Unexpected error with {url}: {str(e)}")
        return False

def main():
    """Main function to run the Ubuntu Image Fetcher"""
    print("Ubuntu Image Fetcher - Respectfully fetching images from the web")
    print("=" * 60)
    
    # Create directory for images
    directory = create_directory()
    
    # Get URLs from user
    urls = get_valid_urls()
    
    if not urls:
        return
    
    print(f"\nAttempting to download {len(urls)} image(s)...")
    
    success_count = 0
    for url in urls:
        print(f"\nProcessing: {url}")
        if download_image(url, directory):
            success_count += 1
    
    print(f"\nDownload completed. {success_count} of {len(urls)} images successfully fetched.")
    print("Images saved in the 'Fetched_Images' directory.")

if __name__ == "__main__":
    main()