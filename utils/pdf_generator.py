
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
import os
import base64
from io import BytesIO


def _styles():
    s = getSampleStyleSheet()

    title = ParagraphStyle(
        "CVTitle",
        parent=s["Title"],
        textColor=colors.HexColor("#263b5a"),
        fontSize=22,
        spaceAfter=2
    )

    subtitle = ParagraphStyle(
        "CVSubtitle",
        parent=s["Normal"],
        textColor=colors.HexColor("#704be0"),
        fontSize=12,
        spaceAfter=6
    )

    heading = ParagraphStyle(
        "CVHeading",
        parent=s["Heading2"],
        textColor=colors.HexColor("#263b5a"),
        fontSize=13,
        spaceBefore=10,
        spaceAfter=5
    )

    body = ParagraphStyle(
        "CVBody",
        parent=s["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=4
    )

    return title, subtitle, heading, body


def safe(value):
    if value is None:
        return ""
    return escape(str(value)).replace("\n", "<br/>")


def generate_pdf(cv_data, template, file_path):

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    title, subtitle, heading, body = _styles()

    content = []
    p = cv_data.get("personal") or {}

    # Profile photo
    photo_mode = cv_data.get(
        "photo_mode",
        "with" if p.get("photo") else "without"
    )

    photo = p.get("photo", "")

    if photo_mode == "with" and photo and isinstance(photo, str):
        try:
            if photo.startswith("data:image"):
                image_data = base64.b64decode(
                    photo.split(",", 1)[1]
                )

                content.append(Image(
                    BytesIO(image_data),
                    width=1.2 * inch,
                    height=1.2 * inch
                ))

            else:
                img_path = photo.lstrip("/")

                if os.path.exists(img_path):
                    content.append(Image(
                        img_path,
                        width=1.2 * inch,
                        height=1.2 * inch
                    ))

            content.append(Spacer(1, 6))

        except Exception:
            pass

    # Name
    name = (
        p.get("first_name", "") + " " +
        p.get("last_name", "")
    ).strip()

    content.append(
        Paragraph(safe(name or "Your Name"), title)
    )

    if p.get("job_title"):
        content.append(
            Paragraph(safe(p["job_title"]), subtitle)
        )

    # Contact
    contact = " | ".join(
        str(x) for x in [
            p.get("email"),
            p.get("phone"),
            p.get("address"),
            p.get("city"),
            p.get("website"),
            p.get("linkedin")
        ] if x
    )

    if contact:
        content.append(Paragraph(safe(contact), body))

    content.append(Spacer(1, 8))

    # Professional Summary
    if cv_data.get("summary"):
        content.append(
            Paragraph("PROFESSIONAL SUMMARY", heading)
        )
        content.append(
            Paragraph(safe(cv_data["summary"]), body)
        )

    # Work Experience
    exps = cv_data.get("experience", [])

    if exps:
        content.append(
            Paragraph("WORK EXPERIENCE", heading)
        )

        for e in exps:
            content.append(Paragraph(
                f"<b>{safe(e.get('title'))}</b> — "
                f"{safe(e.get('company'))}",
                body
            ))

            dates = (
                f"{safe(e.get('start'))} - "
                f"{safe(e.get('end') or 'Present')}"
            )

            if e.get("location"):
                dates += f" | {safe(e['location'])}"

            content.append(Paragraph(dates, body))

            if e.get("description"):
                content.append(
                    Paragraph(safe(e["description"]), body)
                )

            content.append(Spacer(1, 4))

    # Education
    edus = cv_data.get("education", [])

    if edus:
        content.append(Paragraph("EDUCATION", heading))

        for e in edus:
            content.append(Paragraph(
                f"<b>{safe(e.get('degree'))}</b> — "
                f"{safe(e.get('school'))}",
                body
            ))

            content.append(Paragraph(
                f"{safe(e.get('start'))} - "
                f"{safe(e.get('end'))}",
                body
            ))

            if e.get("description"):
                content.append(
                    Paragraph(safe(e["description"]), body)
                )

            content.append(Spacer(1, 4))

    # Skills
    skills = cv_data.get("skills", [])

    if skills:
        content.append(Paragraph("SKILLS", heading))

        if isinstance(skills, list):
            content.append(Paragraph(
                " • ".join(safe(x) for x in skills),
                body
            ))
        else:
            content.append(Paragraph(safe(skills), body))

    # Languages
    langs = cv_data.get("languages", [])

    if langs:
        content.append(Paragraph("LANGUAGES", heading))

        for item in langs:
            if isinstance(item, dict):
                content.append(Paragraph(
                    f"{safe(item.get('name'))} — "
                    f"{safe(item.get('level'))}",
                    body
                ))
            else:
                content.append(
                    Paragraph(safe(item), body)
                )

    # Certificates
    certs = cv_data.get("certificates", [])

    if certs:
        content.append(Paragraph("CERTIFICATES", heading))

        for c in certs:
            content.append(Paragraph(
                f"{safe(c.get('name'))} "
                f"({safe(c.get('issuer'))}, "
                f"{safe(c.get('date'))})",
                body
            ))

    # Projects
    projs = cv_data.get("projects", [])

    if projs:
        content.append(Paragraph("PROJECTS", heading))

        for pr in projs:
            content.append(Paragraph(
                f"<b>{safe(pr.get('name'))}</b>",
                body
            ))

            if pr.get("description"):
                content.append(
                    Paragraph(safe(pr["description"]), body)
                )

            if pr.get("link"):
                content.append(
                    Paragraph(safe(pr["link"]), body)
                )

    # Hobbies
    hobbies = cv_data.get("hobbies", [])

    if hobbies:
        content.append(Paragraph("HOBBIES", heading))

        if isinstance(hobbies, list):
            content.append(Paragraph(
                ", ".join(safe(x) for x in hobbies),
                body
            ))
        else:
            content.append(Paragraph(safe(hobbies), body))

    # References
    refs = cv_data.get("references", [])

    if refs:
        content.append(Paragraph("REFERENCES", heading))

        for r in refs:
            content.append(Paragraph(
                f"{safe(r.get('name'))} — "
                f"{safe(r.get('title'))}, "
                f"{safe(r.get('company'))}",
                body
            ))

            content.append(Paragraph(
                f"{safe(r.get('email'))} | "
                f"{safe(r.get('phone'))}",
                body
            ))

    # Custom Sections
    custom_sections = (
        cv_data.get("custom_sections")
        or cv_data.get("custom")
        or []
    )

    for section in custom_sections:
        section_title = section.get("title", "CUSTOM")
        section_content = section.get("content", "")

        if section_title:
            content.append(Paragraph(
                safe(section_title).upper(),
                heading
            ))

        if section_content:
            content.append(
                Paragraph(safe(section_content), body)
            )

    document.build(content)
