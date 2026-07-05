"""
app.py
======
Entry point Flask — Sistem Pendukung Keputusan Pemilihan Resep Masakan
Jaccard Similarity & Ingredient Matching
"""

import os
from datetime import datetime, timezone
from flask import Flask
from flask.sessions import SecureCookieSessionInterface, SessionMixin
from config import Config
from models.recipe import close_db
from routes.user import user_bp
from routes.admin import admin_bp
from routes.api import api_bp


class PatchedSessionInterface(SecureCookieSessionInterface):
    """
    Patch untuk mengatasi incompatibility antara Flask (>=3.1) dan Werkzeug (<3.0.3).
    Flask memanggil set_cookie(partitioned=...) yang belum didukung Werkzeug versi lama.
    """

    def save_session(self, app, session: SessionMixin, response) -> None:
        name      = self.get_cookie_name(app)
        domain    = self.get_cookie_domain(app)
        path      = self.get_cookie_path(app)
        secure    = self.get_cookie_secure(app)
        samesite  = self.get_cookie_samesite(app)
        httponly  = self.get_cookie_httponly(app)

        if session.accessed:
            response.vary.add("Cookie")

        if not session:
            if session.modified:
                response.delete_cookie(
                    name, domain=domain, path=path,
                    secure=secure, samesite=samesite, httponly=httponly,
                )
                response.vary.add("Cookie")
            return

        if not self.should_set_cookie(app, session):
            return

        expires = self.get_expiration_time(app, session)
        val = self.get_signing_serializer(app).dumps(dict(session))
        response.set_cookie(
            name, val,
            expires=expires,
            httponly=httponly,
            domain=domain,
            path=path,
            secure=secure,
            samesite=samesite,
            # 'partitioned' sengaja dihilangkan agar kompatibel dengan Werkzeug < 3.0.3
        )
        response.vary.add("Cookie")


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Patch session interface (fix Flask/Werkzeug version mismatch)
    app.session_interface = PatchedSessionInterface()

    # Pastikan folder upload ada
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # Tutup koneksi DB saat request selesai
    app.teardown_appcontext(close_db)

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

