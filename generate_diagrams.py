"""Generate Gambar 2.1 (Kerangka Pikir) dan Gambar 3.1 (Tahapan Design Cycle) sebagai PNG.

Pemakaian:  python generate_diagrams.py
Output   :  gambar/gambar_2_1_kerangka_pikir.png
            gambar/gambar_3_1_design_cycle.png

Gaya mengikuti gambar BPMN di skripsi: hitam-putih, Times New Roman, garis tebal.
Ukuran kanvas dibuat sesuai lebar teks di Word (14 cm) sehingga font tampil ~8-9 pt.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path(__file__).parent / "gambar"
OUT.mkdir(exist_ok=True)

DPI = 300
W = 14.0 / 2.54  # lebar gambar dalam inci (14 cm)
FONT = "Times New Roman"
plt.rcParams["font.family"] = [FONT, "DejaVu Serif"]

FS_TITLE = 8.6
FS_BODY = 8.0
LW = 1.2
GRAY = "#F2F2F2"


# --------------------------------------------------------------------------
# helper
# --------------------------------------------------------------------------
class Canvas:
    """Kanvas dengan koordinat dalam inci, titik (0,0) di kiri-atas, y ke bawah."""

    def __init__(self, width, height):
        self.w, self.h = width, height
        self.fig = plt.figure(figsize=(width, height), dpi=DPI)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(height, 0)
        self.ax.axis("off")
        self.fig.canvas.draw()
        self.r = self.fig.canvas.get_renderer()

    def text_w(self, s, size, weight="normal", style="normal"):
        t = self.ax.text(0, 0, s, fontsize=size, fontweight=weight, fontstyle=style)
        bb = t.get_window_extent(self.r)
        t.remove()
        return bb.width / DPI

    def wrap(self, s, max_w, size, weight="normal", style="normal"):
        """Bungkus teks per kata berdasarkan lebar terukur."""
        lines = []
        for para in s.split("\n"):
            cur = ""
            for word in para.split():
                trial = f"{cur} {word}".strip()
                if cur and self.text_w(trial, size, weight, style) > max_w:
                    lines.append(cur)
                    cur = word
                else:
                    cur = trial
            lines.append(cur)
        return lines

    def save(self, path):
        self.fig.savefig(path, dpi=DPI, facecolor="white")
        plt.close(self.fig)


def arrow(cv, p0, p1, dashed=False, rad=0.0, lw=LW, shrink=0):
    cv.ax.add_patch(
        FancyArrowPatch(
            p0, p1,
            arrowstyle="-|>", mutation_scale=9, lw=lw, color="black",
            linestyle=(0, (4, 2.5)) if dashed else "-",
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=shrink, shrinkB=shrink, zorder=3,
        )
    )


def line(cv, pts, dashed=False, lw=LW):
    xs, ys = zip(*pts)
    cv.ax.plot(xs, ys, color="black", lw=lw, solid_capstyle="butt",
               linestyle=(0, (4, 2.5)) if dashed else "-", zorder=3)


# --------------------------------------------------------------------------
# Gambar 2.1 - Kerangka Pikir Penelitian
# --------------------------------------------------------------------------
# (jenis, judul, isi) ; jenis: "term" | "box" ; fase menandai kelompok design cycle
FLOW = [
    dict(kind="term", title="Mulai"),
    dict(kind="box", title="Identifikasi Topik",
         body="Analisis dan Perancangan Sistem Informasi Manajemen Pesanan Kustom B2B "
              "Berbasis Odoo ERP pada PT Brava Inti Mastaka"),
    dict(kind="box", title="Menentukan Objek",
         body="Analisis dan perancangan dilakukan pada PT Brava Inti Mastaka"),
    dict(kind="box", title="Melakukan Pengumpulan Data",
         body="1. Pengumpulan data primer dengan metode wawancara dan observasi\n"
              "2. Pengumpulan data sekunder dengan studi pustaka dan dokumentasi",
         left=True),
    dict(kind="box", title="Melakukan Analisis dan Identifikasi Masalah",
         body="Melakukan analisis terhadap hasil wawancara, observasi, dan dokumentasi "
              "untuk merumuskan masalah dan kebutuhan sistem"),
    dict(kind="box", title="Membuat Inisiasi Solusi",
         body="Membuat solusi dari permasalahan melalui Fit-Gap Analysis terhadap "
              "kapabilitas Odoo ERP"),
    dict(kind="box",
         title="Menganalisis, Merancang, dan Mendesain Model dan Proses Bisnis",
         body="Model BPMN As-Is dan To-Be"),
    dict(kind="box",
         title="Menganalisis, Merancang, dan Mendesain Model Sistem Informasi",
         body="Use case, activity/sequence diagram, domain model, dan role and access matrix"),
    dict(kind="box", title="Membuat Prototipe Awal"),
    dict(kind="box", title="Memvalidasi Prototipe",
         body="Kuesioner System Usability Scale (SUS)"),
    dict(kind="box", title="Menyusun Hasil dan Kesimpulan"),
    dict(kind="term", title="Selesai"),
]


def kerangka_pikir():
    # lebar elemen (inci)
    band_w = 0.0          # pita fase di kiri
    gap = 0.0
    box_w = 4.9           # lebar kotak langkah
    pad_x, pad_y = 0.10, 0.06
    lh = 0.140             # tinggi baris teks
    arrow_len = 0.17
    group_pad = 0.0       # ruang di dalam pita fase
    margin = 0.06

    # pass 1: ukur isi
    probe = Canvas(W, 3)
    items = []
    for n in FLOW:
        it = dict(n)
        if n["kind"] == "term":
            it["h"] = 0.30
            it["w"] = 1.15
        else:
            tl = probe.wrap(n["title"], box_w - 2 * pad_x, FS_TITLE, "bold")
            bl = []
            if n.get("body"):
                for para in n["body"].split("\n"):
                    # butir bernomor: indent gantung
                    bl += probe.wrap(para, box_w - 2 * pad_x - (0.14 if n.get("left") else 0), FS_BODY)
            it["tl"], it["bl"] = tl, bl
            it["h"] = 2 * pad_y + (len(tl) + len(bl)) * lh + (0.02 if bl else 0)
            it["w"] = box_w
        items.append(it)
    plt.close(probe.fig)

    # posisi vertikal
    y = margin
    prev_phase = None
    for i, it in enumerate(items):
        if i > 0:
            ph = it.get("phase")
            extra = group_pad if (ph != prev_phase and (ph or prev_phase)) else 0
            # tambahan jarak saat masuk/keluar kelompok fase
            y += arrow_len + (extra if ph else 0) + (group_pad if (prev_phase and ph != prev_phase) else 0)
        it["y0"] = y
        y += it["h"]
        prev_phase = it.get("phase")
    H = y + margin

    # pusatkan kotak: kolom diagram = band + gap + box
    total_w = band_w + gap + box_w + group_pad  # ruang kanan agar garis fase tidak menempel kotak
    x_band = (W - total_w) / 2
    x_box = x_band + band_w + gap
    cx = x_box + box_w / 2

    cv = Canvas(W, H)
    ax = cv.ax

    # pita fase (digambar dulu, di belakang)
    phases = []
    for it in items:
        ph = it.get("phase")
        if ph:
            if not phases or phases[-1]["name"] != ph:
                phases.append(dict(name=ph, y0=it["y0"], y1=it["y0"] + it["h"]))
            else:
                phases[-1]["y1"] = it["y0"] + it["h"]
    for p in phases:
        top, bot = p["y0"] - group_pad, p["y1"] + group_pad
        ax.add_patch(Rectangle((x_band, top), total_w, bot - top, fill=False,
                               ec="black", lw=LW, ls=(0, (5, 3)), zorder=1))
        ax.add_patch(Rectangle((x_band, top), band_w, bot - top, fc=GRAY, ec="black",
                               lw=LW, zorder=2))
        ax.text(x_band + band_w / 2, (top + bot) / 2, p["name"], rotation=90,
                ha="center", va="center", fontsize=FS_TITLE, fontweight="bold", zorder=4)

    # node
    for it in items:
        y0, h, w = it["y0"], it["h"], it["w"]
        x0 = cx - w / 2
        if it["kind"] == "term":
            ax.add_patch(FancyBboxPatch((x0 + h / 2, y0), w - h, h,
                                        boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                        fc="white", ec="black", lw=LW + 0.3, zorder=3,
                                        mutation_aspect=1))
            ax.text(cx, y0 + h / 2, it["title"], ha="center", va="center",
                    fontsize=FS_TITLE, fontweight="bold", zorder=4)
        else:
            ax.add_patch(FancyBboxPatch((x0, y0), w, h,
                                        boxstyle="round,pad=0,rounding_size=0.05",
                                        fc="white", ec="black", lw=LW, zorder=3))
            ty = y0 + pad_y + lh / 2
            for s in it["tl"]:
                ax.text(cx, ty, s, ha="center", va="center", fontsize=FS_TITLE,
                        fontweight="bold", zorder=4)
                ty += lh
            ty += 0.02
            for s in it["bl"]:
                if it.get("left"):
                    ax.text(x0 + pad_x, ty, s, ha="left", va="center", fontsize=FS_BODY, zorder=4)
                else:
                    ax.text(cx, ty, s, ha="center", va="center", fontsize=FS_BODY, zorder=4)
                ty += lh

    # panah antar node
    for a, b in zip(items, items[1:]):
        arrow(cv, (cx, a["y0"] + a["h"]), (cx, b["y0"]))

    cv.save(OUT / "gambar_2_1_kerangka_pikir.png")
    return W, H


# --------------------------------------------------------------------------
# Gambar 3.1 - Tahapan Penelitian Berdasarkan Design Cycle
# --------------------------------------------------------------------------
STAGES = [
    dict(name="Problem Investigation",
         body="Wawancara, observasi, dan dokumentasi; proses As-Is, kendala, dan kebutuhan sistem"),
    dict(name="Treatment Design",
         body="Fit-Gap Analysis, BPMN To-Be, role and access matrix"),
    dict(name="Treatment Validation",
         body="Prototipe, Kuesioner SUS"),
]


def design_cycle():
    col_w = 1.46
    gap = 0.46
    pad_x, pad_y = 0.09, 0.09
    lh = 0.145
    margin = 0.08
    n = len(STAGES)
    total_w = n * col_w + (n - 1) * gap
    x_start = (W - total_w) / 2

    probe = Canvas(W, 3)
    hdr_lines = [probe.wrap(s["name"], col_w - 2 * pad_x, FS_TITLE + 0.4, "bold") for s in STAGES]
    body_lines = [probe.wrap(s["body"], col_w - 2 * pad_x, FS_BODY) for s in STAGES]
    plt.close(probe.fig)

    hdr_h = 2 * pad_y + 2 * lh * 1.05          # header dua baris (rata untuk ketiganya)
    body_h = 2 * pad_y + max(len(b) for b in body_lines) * lh
    rm_h = 2 * pad_y + 2 * lh
    v_gap = 0.26
    loop_h = 0.0                              # ruang panah iterasi di atas header

    H = margin + loop_h + hdr_h + v_gap + body_h + margin
    cv = Canvas(W, H)
    ax = cv.ax

    y_hdr = margin + loop_h
    y_body = y_hdr + hdr_h + v_gap

    xs = [x_start + i * (col_w + gap) for i in range(n)]
    for i, s in enumerate(STAGES):
        x0, cx = xs[i], xs[i] + col_w / 2
        # header
        ax.add_patch(FancyBboxPatch((x0, y_hdr), col_w, hdr_h,
                                    boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=GRAY, ec="black", lw=LW + 0.2, zorder=3))
        ty = y_hdr + hdr_h / 2 - (len(hdr_lines[i]) - 1) * lh * 1.05 / 2
        for ln in hdr_lines[i]:
            ax.text(cx, ty, ln, ha="center", va="center", fontsize=FS_TITLE + 0.4,
                    fontweight="bold", zorder=4)
            ty += lh * 1.05
        # isi
        ax.add_patch(FancyBboxPatch((x0, y_body), col_w, body_h,
                                    boxstyle="round,pad=0,rounding_size=0.05",
                                    fc="white", ec="black", lw=LW, zorder=3))
        ty = y_body + body_h / 2 - (len(body_lines[i]) - 1) * lh / 2
        for ln in body_lines[i]:
            ax.text(cx, ty, ln, ha="center", va="center", fontsize=FS_BODY, zorder=4)
            ty += lh
        # panah vertikal
        arrow(cv, (cx, y_hdr + hdr_h), (cx, y_body))
        # panah horizontal antar tahap (header)
        if i < n - 1:
            arrow(cv, (x0 + col_w, y_hdr + hdr_h / 2), (xs[i + 1], y_hdr + hdr_h / 2), lw=LW + 0.4)

    cv.save(OUT / "gambar_3_1_design_cycle.png")
    return W, H


if __name__ == "__main__":
    for fn in (kerangka_pikir, design_cycle):
        w, h = fn()
        print(f"{fn.__name__}: {w:.2f} x {h:.2f} in  ({w * 2.54:.1f} x {h * 2.54:.1f} cm)")
