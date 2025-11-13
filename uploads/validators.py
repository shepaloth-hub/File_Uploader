import re
import hashlib
import magic
from rest_framework.exceptions import ValidationError
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile


ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.pdf'}
MAX_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
FILENAME_SAFE_RE = re.compile(r'[^A-Za-z0-9._-]')

def sanitize_filename(filename: str) -> str:
    """Remove disallowed characters and limit filename to 200 chars."""
    name = FILENAME_SAFE_RE.sub('', filename)
    return name[:200]

def get_extension(filename: str) -> str:
    """Return the file extension in lowercase, including the dot."""
    idx = filename.rfind('.')
    return filename[idx:].lower() if idx != -1 else ''

def compute_sha256(file_obj) -> str:
    """Compute SHA256 hash of a file-like object."""
    sha = hashlib.sha256()
    file_obj.seek(0)
    for chunk in iter(lambda: file_obj.read(8192), b''):
        sha.update(chunk)
    file_obj.seek(0)
    return sha.hexdigest()


def detect_mime_type(file_obj) -> str:
    file_obj.seek(0)
    header = file_obj.read(2048)
    mime = magic.from_buffer(header, mime=True)
    file_obj.seek(0)
    return mime or ''

def is_pdf_valid(file_obj) -> bool:
    """Check if the file starts with '%PDF-'."""
    file_obj.seek(0)
    start = file_obj.read(5)
    file_obj.seek(0)
    return start == b'%PDF-'

def validate_file_upload(file_obj, filename):

    """
    Validate file according to rules:
    - Allowed extensions
    - Max size 10 MB
    - PDF validation
    - MIME matches extension
    Returns dict with sanitized_name, extension, mime_type, size_bytes, sha256, is_image
    """

    sanitized = sanitize_filename(filename)
    ext = get_extension(sanitized)

    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError({'file': 'Extension not allowed.'})

    file_obj.seek(0, 2)
    size = file_obj.tell()
    file_obj.seek(0)
    if size > MAX_SIZE_BYTES:
        raise ValidationError({'file': 'File exceeds maximum size of 10 MB.'})

    mime = detect_mime_type(file_obj)
    if ext == '.pdf':
        if not (mime == 'application/pdf' and is_pdf_valid(file_obj)):
            raise ValidationError({'file': 'Uploaded file is not a valid PDF.'})
    else:
        if mime and not mime.startswith('image/'):
            if mime != 'application/octet-stream':
                raise ValidationError({'file': 'Uploaded file MIME does not match image extension.'})

    is_image = mime.startswith('image/')
    sha = compute_sha256(file_obj)
    return {
        'sanitized_name': sanitized,
        'extension': ext,
        'mime_type': mime or 'application/octet-stream',
        'size_bytes': size,
        'sha256': sha,
        'is_image': is_image,
    }

def test_upload_valid_image_and_sha(self):
    img = Image.new("RGB", (1, 1), color=(255, 0, 0))
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    uploaded_file = SimpleUploadedFile(
        "test.png", buf.read(), content_type="image/png")
    data = validate_file_upload(uploaded_file, uploaded_file.name)
    self.assertTrue(data['is_image'])
    self.assertEqual(data['extension'], '.png')
    self.assertTrue(data['mime_type'].startswith('image/'))
    self.assertEqual(len(data['sha256']), 64)

if __name__ == "__main__":
    test_upload_valid_image_and_sha()
