-- ============================================================
-- SCHEMA DATABASE: siapmasak
-- Sistem Pendukung Keputusan Pemilihan Resep Masakan
-- ============================================================

CREATE DATABASE IF NOT EXISTS siapmasak
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE siapmasak;

-- Tabel utama resep
CREATE TABLE IF NOT EXISTS resep (
    id_resep        INT AUTO_INCREMENT PRIMARY KEY,
    nama_resep      VARCHAR(255) NOT NULL,
    bahan_mentah    TEXT COMMENT 'Teks bahan asli sebelum preprocessing',
    cara_masak      TEXT,
    porsi_dasar     INT DEFAULT 4 COMMENT 'Hasil T12: angka porsi dasar P₀',
    bahan_processed TEXT COMMENT 'Hasil preprocessing T1-T11: nama bahan unik (comma-separated)',
    bahan_terukur   TEXT COMMENT 'JSON list [{nama, jumlah, satuan}] bahan terukur untuk MRS',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
