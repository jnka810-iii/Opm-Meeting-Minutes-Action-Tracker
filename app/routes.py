import json
import os
import uuid
from flask import (
    Blueprint,
    render_template,
    request,
    flash,
    redirect,
    url_for,
    send_file,
    jsonify,
    current_app,
)
from docx import Document

from app.extensions import db
from app.models import Meeting
from app.services.ai_service import (
    process_meeting_transcript,
    chat_with_meeting_context,
)
from app.services.pdf_service import create_meeting_minutes_pdf

main_bp = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"txt", "md", "docx"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text(file_path):
    try:
        if file_path.endswith((".txt", ".md")):
            raw = open(file_path, "rb").read()
            try:
                return raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                return raw.decode("cp874")  # Thai Windows / TIS-620 text files
        elif file_path.endswith(".docx"):
            doc = Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])
    except Exception as e:
        print(f"Read Error: {e}")
        return None


@main_bp.route("/")
def homepage():
    return render_template("index.html")


@main_bp.route("/upload")
def upload_page():
    return render_template("upload.html")


@main_bp.route("/process", methods=["POST"])
def process_transcript():
    transcript_text = ""
    title = request.form.get("meeting_title", "").strip() or "ไม่มีชื่อ"

    if request.form.get("transcript_text", "").strip():
        transcript_text = request.form.get("transcript_text")
    else:
        file = request.files.get("transcript_file")
        if file and allowed_file(file.filename):
            # secure_filename drops Thai chars ("ประชุม.md" -> "md"), losing the extension; use a random name instead.
            filename = f"{uuid.uuid4().hex}.{file.filename.rsplit('.', 1)[1].lower()}"
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            file.save(filepath)
            transcript_text = extract_text(filepath)
            os.remove(filepath)

    if not transcript_text or len(transcript_text) < 20:
        flash("ข้อความบันทึกการประชุมสั้นเกินไป หรืออ่านไฟล์ไม่ได้", "error")
        return redirect(url_for("main.upload_page"))

    try:
        ai_res = process_meeting_transcript(transcript_text)
        meeting = Meeting(
            title=title,
            summary=ai_res.get("summary"),
            action_items=ai_res.get("action_items"),
            decisions=ai_res.get("decisions"),
            original_transcript=transcript_text,
            sentiment=ai_res.get("sentiment"),
            keywords=ai_res.get("keywords"),
        )
        db.session.add(meeting)
        db.session.commit()
        if ai_res.get("note"):
            flash(ai_res["note"], "warning")
        flash("AI ร่างเสร็จแล้ว กรุณาตรวจและแก้ไขก่อนกดยอมรับ", "info")
        return redirect(url_for("main.view_results", meeting_id=meeting.id))
    except Exception as e:
        print(f"Error: {e}")
        flash(f"ประมวลผลไม่สำเร็จ: {e}", "error")
        return redirect(url_for("main.upload_page"))


@main_bp.route("/results/<int:meeting_id>")
def view_results(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    return render_template("results.html", meeting=meeting)


@main_bp.route("/review/<int:meeting_id>", methods=["POST"])
def review_meeting(meeting_id):
    """Human-in-the-loop: a person accepts (after editing) or discards the AI draft."""
    meeting = Meeting.query.get_or_404(meeting_id)
    if meeting.status != "DRAFT_AI":
        flash("ร่างนี้ได้รับการตรวจไปแล้ว", "warning")
        return redirect(url_for("main.view_results", meeting_id=meeting_id))

    if request.form.get("decision") == "reject":
        meeting.status = "REJECTED"
        db.session.commit()
        flash("ทิ้งร่างแล้ว", "success")
        return redirect(url_for("main.view_results", meeting_id=meeting_id))

    def lines(name):
        return [x.strip() for x in request.form.get(name, "").splitlines() if x.strip()]

    actions = []
    for row in lines("action_items"):  # "งาน | ผู้รับผิดชอบ | กำหนดส่ง"
        parts = [p.strip() for p in row.split("|")] + ["", ""]
        if parts[0]:
            actions.append({"task": parts[0], "owner": parts[1] or "TBD", "deadline": parts[2] or "TBD"})

    title = request.form.get("meeting_title", "").strip()
    if title:
        meeting.title = title[:200]
    meeting.summary = json.dumps(lines("summary"))
    meeting.decisions = json.dumps(lines("decisions"))
    meeting.action_items = json.dumps(actions)
    meeting.status = "ACCEPTED"
    db.session.commit()
    flash("ยอมรับแล้ว สร้างรายงานเรียบร้อย", "success")
    return redirect(url_for("main.view_results", meeting_id=meeting_id))


@main_bp.route("/history")
def past_meetings():
    status = request.args.get("status")
    status = status if status in ("DRAFT_AI", "ACCEPTED", "REJECTED") else None
    counts = dict(db.session.query(Meeting.status, db.func.count()).group_by(Meeting.status).all())
    query = Meeting.query.filter_by(status=status) if status else Meeting.query
    meetings = query.order_by(Meeting.date_created.desc()).all()
    return render_template("past_meetings.html", meetings=meetings, status=status, counts=counts)


@main_bp.route("/export/<int:meeting_id>")
def export_pdf(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    if meeting.status != "ACCEPTED":
        flash("ต้องตรวจและยอมรับร่างก่อนส่งออก PDF", "warning")
        return redirect(url_for("main.view_results", meeting_id=meeting_id))
    try:
        pdf_path = create_meeting_minutes_pdf(meeting)
        return send_file(
            pdf_path, as_attachment=True, download_name=os.path.basename(pdf_path)
        )
    except Exception as e:
        flash(f"ส่งออกไม่สำเร็จ: {e}", "error")
        return redirect(url_for("main.view_results", meeting_id=meeting_id))


@main_bp.route("/api/chat", methods=["POST"])
def chat_api():
    data = request.json
    meeting = Meeting.query.get_or_404(data.get("meeting_id"))
    answer = chat_with_meeting_context(
        meeting.original_transcript, data.get("question")
    )
    return jsonify({"answer": answer})


@main_bp.route("/delete_meeting/<int:meeting_id>", methods=["POST"])
def delete_meeting(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    db.session.delete(meeting)
    db.session.commit()
    flash("ลบการประชุมแล้ว", "success")
    return redirect(url_for("main.past_meetings"))


@main_bp.route("/api/meetings")
def api_meetings():
    meetings = Meeting.query.order_by(Meeting.date_created.desc()).all()
    return jsonify([
        {
            "id": m.id,
            "title": m.title,
            "status": m.status,
            "date_created": m.date_created.isoformat(),
            "summary": m.get_summary(),
            "action_items": m.get_action_items(),
            "decisions": m.get_decisions(),
        }
        for m in meetings
    ])
