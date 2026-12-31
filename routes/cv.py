
from flask import (
    Blueprint, render_template, request, redirect,
    session, send_file, current_app, jsonify
)
import os
import copy

from werkzeug.utils import secure_filename
from utils.pdf_generator import generate_pdf
from models import db, CV

cv = Blueprint("cv", __name__)

if os.environ.get("VERCEL"):
    UPLOAD_DIR = "/tmp/cv-maker-uploads"
else:
    UPLOAD_DIR = os.path.join("static", "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)

DEFAULT_DATA = {
    "personal": {
        "first_name": "",
        "last_name": "",
        "job_title": "",
        "email": "",
        "phone": "",
        "address": "",
        "city": "",
        "postal": "",
        "website": "",
        "linkedin": "",
        "photo": ""
    },
    "photo_mode": "without",
    "summary": "",
    "experience": [],
    "education": [],
    "skills": [],
    "languages": [],
    "certificates": [],
    "projects": [],
    "hobbies": [],
    "references": [],
    "custom": [],
    "custom_sections": [],
    "section_order": [
        "personal", "summary", "experience",
        "education", "skills", "languages",
        "certificates", "projects", "hobbies",
        "references", "custom"
    ],
    "template": "modern"
}


def _owner(cv_id):
    return CV.query.filter_by(
        id=cv_id,
        user_id=session["user_id"]
    ).first_or_404()


@cv.route("/create-cv", methods=["GET", "POST"])
def create_cv():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        data = request.get_json(silent=True) or {}
        p = data.get("personal", {})

        title = (
            p.get("first_name", "") + " " +
            p.get("last_name", "")
        ).strip() or "Untitled CV"

        new_cv = CV(
            title=title + " - CV",
            data={**DEFAULT_DATA, **data},
            template=data.get("template", "modern"),
            user_id=session["user_id"]
        )

        db.session.add(new_cv)
        db.session.commit()

        return jsonify({"id": new_cv.id})

    return render_template(
        "create_cv.html",
        cv=None,
        data=DEFAULT_DATA
    )


@cv.route("/edit-cv/<int:cv_id>", methods=["GET"])
def edit_cv(cv_id):

    if "user_id" not in session:
        return redirect("/login")

    user_cv = _owner(cv_id)
    data = user_cv.data or {}

    if "full_name" in data and "personal" not in data:

        parts = str(data.get("full_name", "")).split(" ", 1)

        data = {
            **DEFAULT_DATA,
            **data,
            "personal": {
                "first_name": parts[0] if parts else "",
                "last_name": parts[1] if len(parts) > 1 else "",
                "job_title": data.get("job_title", ""),
                "email": data.get("email", ""),
                "phone": data.get("phone", ""),
                "address": data.get("address", "")
            },
            "summary": data.get("summary", "")
        }

    merged = {**DEFAULT_DATA, **data}

    # Preserve existing photo and photo mode
    merged["personal"] = {
        **DEFAULT_DATA["personal"],
        **(data.get("personal") or {})
    }

    merged["photo_mode"] = data.get(
        "photo_mode",
        "with" if merged["personal"].get("photo") else "without"
    )

    return render_template(
        "create_cv.html",
        cv=user_cv,
        data=merged
    )


@cv.route("/save-cv/<int:cv_id>", methods=["POST"])
def save_cv(cv_id):

    if "user_id" not in session:
        return jsonify({"error": "unauthorized"}), 401

    user_cv = _owner(cv_id)
    data = request.get_json(silent=True) or {}

    p = data.get("personal") or {}

    # Save selected photo mode
    photo_mode = data.get("photo_mode", "without")

    if photo_mode not in ("with", "without"):
        photo_mode = "without"

    data["photo_mode"] = photo_mode

    user_cv.data = {**DEFAULT_DATA, **data}
    user_cv.template = data.get("template", user_cv.template)

    title = (
        p.get("first_name", "") + " " +
        p.get("last_name", "")
    ).strip() or "Untitled"

    user_cv.title = title + " - CV"

    db.session.commit()

    return jsonify({
        "ok": True,
        "photo_mode": photo_mode
    })


@cv.route("/upload-photo/<int:cv_id>", methods=["POST"])
def upload_photo(cv_id):

    if "user_id" not in session:
        return jsonify({"error": "unauth"}), 401

    user_cv = _owner(cv_id)
    f = request.files.get("photo")

    if not f:
        return jsonify({"error": "no file"}), 400

    ext = os.path.splitext(f.filename)[1].lower()

    if ext not in (".jpg", ".jpeg", ".png", ".webp"):
        return jsonify({"error": "bad type"}), 400

    fname = secure_filename(f"cv{cv_id}{ext}")
    path = os.path.join(UPLOAD_DIR, fname)

    f.save(path)

    data = user_cv.data or {}
    data.setdefault("personal", {})
    data["personal"]["photo"] = "/static/uploads/" + fname
    data["photo_mode"] = "with"

    user_cv.data = data
    db.session.commit()

    return jsonify({
        "url": data["personal"]["photo"]
    })


@cv.route("/duplicate-cv/<int:cv_id>", methods=["POST"])
def duplicate_cv(cv_id):

    if "user_id" not in session:
        return redirect("/login")

    user_cv = _owner(cv_id)

    new_cv = CV(
        title=user_cv.title,
        data=copy.deepcopy(user_cv.data),
        template=user_cv.template,
        user_id=session["user_id"]
    )

    db.session.add(new_cv)
    db.session.commit()

    return redirect("/dashboard")


@cv.route("/delete-cv/<int:cv_id>", methods=["POST"])
def delete_cv(cv_id):

    if "user_id" not in session:
        return redirect("/login")

    user_cv = _owner(cv_id)

    db.session.delete(user_cv)
    db.session.commit()

    return redirect("/dashboard")


@cv.route("/preview/<int:cv_id>")
def preview_cv(cv_id):

    if "user_id" not in session:
        return redirect("/login")

    user_cv = _owner(cv_id)

    return render_template(
        "preview.html",
        cv=user_cv
    )


@cv.route("/download-pdf/<int:cv_id>")
def download_pdf(cv_id):

    if "user_id" not in session:
        return redirect("/login")

    user_cv = _owner(cv_id)
    cv_data = user_cv.data or {}

    file_path = os.path.join(
        current_app.instance_path,
        f"cv_{user_cv.id}.pdf"
    )

    generate_pdf(
        cv_data,
        user_cv.template,
        file_path
    )

    return send_file(
        file_path,
        as_attachment=True,
        download_name="My_Professional_CV.pdf"
    )
