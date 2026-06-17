import os
import re
import uuid

from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {
    "pdf", "jpg", "jpeg", "png", "webp", "heic", "heif",
}


def allowed_file(filename):
    """Return True if the filename has an extension we accept."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def slugify_name(name):
    if not name:
        return "user"
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return name or "user"


def build_unique_filename(person_name, original_filename):
    safe_original = secure_filename(original_filename or "")
    ext = ""
    if "." in safe_original:
        ext = "." + safe_original.rsplit(".", 1)[1].lower()

    slug = slugify_name(person_name)
    unique_id = uuid.uuid4().hex
    return f"{slug}_{unique_id}{ext}"


def save_uploaded_file(file_storage, person_name, upload_folder):
    if file_storage is None or not file_storage.filename:
        return None

    if not allowed_file(file_storage.filename):
        raise ValueError(
            f"File type not allowed for '{file_storage.filename}'. "
            f"Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    filename = build_unique_filename(person_name, file_storage.filename)
    destination = os.path.join(upload_folder, filename)
    file_storage.save(destination)
    return filename


def save_uploaded_files(file_storages, person_name, upload_folder):
    """Save multiple files (e.g. blood_reports[]) and return list of filenames."""
    saved = []
    for fs in file_storages:
        filename = save_uploaded_file(fs, person_name, upload_folder)
        if filename:
            saved.append(filename)
    return saved
