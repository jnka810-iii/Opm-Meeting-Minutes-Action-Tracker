from flask import Flask, render_template
from config import Config
from app.extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Extensions
    db.init_app(app)

    from app.models import thai_date, sentiment_th, STATUS_TH

    app.add_template_filter(thai_date)
    app.add_template_filter(sentiment_th)
    app.add_template_global(STATUS_TH, "STATUS_TH")

    # Register Blueprints
    from app.routes import main_bp

    app.register_blueprint(main_bp)

    # Error Pages — without these the 404/500 templates are never rendered
    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return render_template("500.html"), 500

    # Create Tables
    with app.app_context():
        db.create_all()
        # create_all never adds columns; meetings saved before review existed count as accepted
        from sqlalchemy import inspect, text

        if "status" not in {c["name"] for c in inspect(db.engine).get_columns("meeting")}:
            with db.engine.begin() as con:
                con.execute(text("ALTER TABLE meeting ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'ACCEPTED'"))

    return app
