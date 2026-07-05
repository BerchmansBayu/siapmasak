"""
routes/admin.py
===============
Route untuk halaman admin. Semua route di sini dilindungi oleh
decorator @login_required. Akses tanpa login dialihkan ke /admin/login.

Routes:
- GET/POST /admin/login       → Login form
- GET      /admin/logout      → Logout + hapus session
- GET      /admin/dashboard   → Ringkasan admin
- GET      /admin/upload      → Upload CSV dataset
- GET      /admin/recipes     → Halaman CRUD resep
- GET      /admin/evaluation  → Halaman evaluasi sistem
"""

import os
import functools
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, current_app)
from models.recipe import count_resep, get_all_resep

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ── Decorator: login required ────────────────────────────────────────────────

def login_required(f):
    """Decorator: redirect ke login jika admin belum autentikasi."""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated


# ── AUTH ──────────────────────────────────────────────────────────────────────

@admin_bp.route('/')
def index():
    """Redirect URL admin ke dashboard (akan dicek login oleh decorator)."""
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Halaman login admin."""
    # Memastikan pengguna harus login ketika menekan tombol Admin Panel
    if request.method == 'GET':
        session.pop('admin_logged_in', None)
        session.pop('admin_username', None)

    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        valid_user = current_app.config['ADMIN_USERNAME']
        valid_pass = current_app.config['ADMIN_PASSWORD']

        if username == valid_user and password == valid_pass:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            flash('Login berhasil! Selamat datang, Admin.', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            error = 'Username atau password salah. Silakan coba lagi.'

    return render_template('admin/login.html', error=error)


@admin_bp.route('/logout')
def logout():
    """Logout admin: hapus session dan redirect ke login."""
    session.clear()
    flash('Anda telah berhasil logout.', 'info')
    return redirect(url_for('admin.login'))


# ── ADMIN PAGES ───────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard admin: ringkasan dan navigasi menu."""
    total_resep = count_resep()
    return render_template(
        'admin/dashboard.html',
        total_resep=total_resep,
        admin_username=session.get('admin_username', 'Admin')
    )


@admin_bp.route('/upload')
@login_required
def upload():
    """Halaman upload dataset Excel (.xlsx)."""
    return render_template('admin/upload.html')


@admin_bp.route('/recipes')
@login_required
def recipes():
    """Halaman CRUD resep."""
    total_resep = count_resep()
    return render_template('admin/recipes.html', total_resep=total_resep)


