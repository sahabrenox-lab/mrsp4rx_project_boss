import os
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    jsonify,
    render_template,
    request,
    send_file,
    url_for,
)
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.utils import secure_filename
from utils.file_utils import (
    save_uploaded_file,
    save_uploaded_files
)
from utils.gmail_utils import (
    send_consultation_email
)


load_dotenv()  


SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")

SECRET_KEY = "dr_deekhsa_singh_secret_key"
MAX_CONTENT_LENGTH_MB = 25  

app = Flask(__name__)


app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

app.config["SECRET_KEY"] = SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH_MB * 1024 * 1024

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

FILE_FIELDS_SINGLE = ["photo_front", "photo_back", "photo_left", "photo_right"]
FILE_FIELDS_MULTI = ["blood_reports"]


def _collect_form_data():
    data = {}
    for key in request.form:
        values = request.form.getlist(key)
        data[key] = values if len(values) > 1 else values[0]
    return data


def _save_all_files(person_name):
    saved = {}
    for field in FILE_FIELDS_SINGLE:
        file_storage = request.files.get(field)
        if file_storage and file_storage.filename:
            try:
                filename = save_uploaded_file(file_storage, person_name, UPLOAD_FOLDER)
            except ValueError as exc:
                abort(400, description=str(exc))
            if filename:
                saved[field] = [{
                    "filename": filename,
                    "url": url_for("view_file", filename=filename, _external=True),
                }]

    for field in FILE_FIELDS_MULTI:
        file_storages = [f for f in request.files.getlist(field) if f and f.filename]
        if file_storages:
            try:
                filenames = save_uploaded_files(file_storages, person_name, UPLOAD_FOLDER)
            except ValueError as exc:
                abort(400, description=str(exc))
            if filenames:
                saved[field] = [{
                    "filename": fn,
                    "url": url_for("view_file", filename=fn, _external=True),
                } for fn in filenames]

    return saved


@app.route("/", methods=["GET"])  # mn kre toh route change kr dena 
def index():
    return render_template("index.html")


@app.route("/consultation", methods=["POST"])
def consultation():
    data = _collect_form_data()
    person_name = data.get("full_name") or "user"

    files = _save_all_files(person_name)

    now = datetime.now(timezone.utc)
    reference_id = f"FML-{now:%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
    submitted_at = now.strftime("%d %b %Y, %I:%M %p UTC")
    try:
        email_ok, email_info = send_consultation_email(
            smtp_email=SMTP_EMAIL,
            smtp_password=SMTP_APP_PASSWORD,
            receiver_email=ADMIN_EMAIL,
            data=data,
            files=files,
            ref_id=reference_id,
            submitted_at=submitted_at
        )
        if not email_ok:
            app.logger.warning(
                "Email notification failed: %s",
                email_info
            )
    except Exception as exc:
        app.logger.exception(
            "Email notification failed: %s",
            exc
    )

    return jsonify({
        "status": "success",
        "message": "Thanks! Your consultation form has been received.",
        "reference_id": reference_id,
        "uploaded_files": files,
    })


@app.route("/uploads/<filename>", methods=["GET"])
def view_file(filename):
    safe_name = secure_filename(filename)
    if not safe_name or safe_name != filename:
        abort(404)
    file_path = os.path.join(UPLOAD_FOLDER, safe_name)
    if not os.path.isfile(file_path):
        abort(404)
    return send_file(file_path)


@app.errorhandler(400)
def bad_request(exc):
    return jsonify({"status": "error", "message": str(exc.description) if hasattr(exc, "description") else "Bad request."}), 400


@app.errorhandler(413)
def too_large(_exc):
    return jsonify({
        "status": "error",
        "message": "One or more files are too large. Please upload smaller files and try again.",
    }), 413


@app.errorhandler(404)
def not_found(_exc):
    if request.path.startswith("/uploads/"):
        return jsonify({"status": "error", "message": "File not found."}), 404
    return jsonify({"status": "error", "message": "Page not found."}), 404


@app.errorhandler(500)
def server_error(_exc):
    return jsonify({
        "status": "error",
        "message": "Something went wrong on our end. Please try again in a moment.",
    }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)  # mn kre toh debug=False kr dena
