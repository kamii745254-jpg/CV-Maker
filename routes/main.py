from flask import Blueprint, render_template, session, redirect
from models import User, CV

main = Blueprint("main", __name__)


@main.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    user = User.query.get(session["user_id"])

    if not user:
        session.clear()
        return redirect("/login")

    cvs = CV.query.filter_by(user_id=user.id).all()

    return render_template(
        "dashboard.html",
        user=user,
        cvs=cvs
    )