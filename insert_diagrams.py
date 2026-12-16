"""Ganti tabel 'Gambar 2.1' dan 'Gambar 3.1' di skripsi dengan gambar PNG hasil generate_diagrams.py.

Pemakaian:  python insert_diagrams.py
Dokumen asli dicadangkan ke backup/ sebelum diubah.
"""
import copy
import shutil
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image

ROOT = Path(__file__).parent
DOCX = next(ROOT.glob("Skripsi_*.docx"))
IMG = ROOT / "gambar"

# (teks awal tabel, file gambar, deskripsi alt-text)
TARGETS = [
    ("Mulai", IMG / "gambar_2_1_kerangka_pikir.png", "Kerangka Pikir Penelitian"),
    ("Problem Investigation→", IMG / "gambar_3_1_design_cycle.png",
     "Tahapan Penelitian Berdasarkan Design Cycle"),
]
WIDTH_CM = 14.0


def para_text(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def replace_existing(d, alt, img_path):
    """Perbarui PNG dan ukuran gambar yang sudah ada (dicari lewat alt-text)."""
    el = d.element.body.xpath(f'.//wp:docPr[@descr="{alt}"]')[0]
    inline = el.getparent()
    rid = inline.xpath(".//a:blip/@r:embed")[0]
    d.part.related_parts[rid]._blob = img_path.read_bytes()
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    cx = int(Cm(WIDTH_CM))
    cy = int(cx * h_px / w_px)
    for e in inline.iter(qn("wp:extent"), qn("a:ext")):
        e.set("cx", str(cx))
        e.set("cy", str(cy))
    print(f"diperbarui: {alt}  ({WIDTH_CM:.1f} x {cy / 360000:.1f} cm)")


def main():
    backup = ROOT / "backup"
    backup.mkdir(exist_ok=True)
    bk = backup / DOCX.name
    if not bk.exists():
        shutil.copy2(DOCX, bk)

    d = docx.Document(DOCX)
    body = d.element.body
    kids = list(body)

    # paragraf gambar BPMN yang sudah ada dipakai sebagai templat format
    tmpl = next(k for k in kids if k.tag == qn("w:p") and k.findall(".//" + qn("w:drawing"))
                and "BPMN" in "".join(k.xpath(".//wp:docPr/@descr")))
    next_id = 1000

    for start, img_path, alt in TARGETS:
        tbl = next((k for k in kids if k.tag == qn("w:tbl") and para_text(k).startswith(start)), None)
        if tbl is None:  # sudah pernah disisipkan: ganti gambar yang ada
            replace_existing(d, alt, img_path)
            continue
        # pastikan caption yang bersangkutan memang ada tepat sesudah tabel (+ 1 paragraf kosong)
        nxt = tbl.getnext()
        empty = nxt if (nxt.tag == qn("w:p") and not para_text(nxt).strip()) else None
        cap = (empty if empty is not None else tbl).getnext()
        assert para_text(cap).startswith("Gambar"), para_text(cap)

        rid, _ = d.part.get_or_add_image(str(img_path))
        with Image.open(img_path) as im:
            w_px, h_px = im.size
        cx = int(Cm(WIDTH_CM))
        cy = int(cx * h_px / w_px)

        p = copy.deepcopy(tmpl)
        for attr in list(p.attrib):          # buang rsid/paraId duplikat
            if attr.endswith("paraId") or attr.endswith("textId"):
                del p.attrib[attr]
        for e in p.iter(qn("wp:extent"), qn("a:ext")):
            e.set("cx", str(cx))
            e.set("cy", str(cy))
        for e in p.iter(qn("a:blip")):
            e.set(qn("r:embed"), rid)
        for e in p.iter(qn("wp:docPr")):
            e.set("id", str(next_id))
            e.set("name", f"Picture {next_id}")
            e.set("descr", alt)
        for e in p.iter(qn("pic:cNvPr")):
            e.set("name", img_path.name)
        next_id += 1

        tbl.addprevious(p)
        body.remove(tbl)
        if empty is not None:
            body.remove(empty)
        print(f"diganti: {alt}  ({WIDTH_CM:.1f} x {cy / 360000:.1f} cm)")

    d.save(DOCX)


if __name__ == "__main__":
    main()
