from pathlib import Path

import pytest
from PySide6.QtCore import QCoreApplication, QEvent, QTimer
from PySide6.QtWidgets import QApplication

from avisos import history, postales, render, templates


@pytest.fixture(autouse=True)
def entorno(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setattr(templates, "_overrides_cache", {})
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.mark.parametrize("clave", list(postales.CATALOGO))
def test_postal_en_vista_pdf_y_lote(clave, tmp_path):
    plantilla = next(p for p in templates.PLANTILLAS if p.id == "cierre_anual")
    ctx = templates.Contexto(periodo="4T", anio=2026, documentos=plantilla.documentos_def,
                             navidad=True, postal=clave)
    assert templates.TEXTO_NAVIDAD_DEF not in templates.render_cuerpo(ctx, plantilla)
    assert not postales.imagen(clave).isNull()
    info = {}
    vista = render.render_preview(ctx, plantilla, info=info)
    assert not info["desborda"]
    render.render_pdf(ctx, plantilla, tmp_path / "uno.pdf", info=info)
    render.render_pdf_plantilla_texto(ctx, "Título", "Texto", tmp_path / "lote.pdf")
    for archivo in ("uno.pdf", "lote.pdf"):
        assert (tmp_path / archivo).read_bytes().startswith(b"%PDF")
    ctx.postal = ""
    ctx.navidad = False
    sin = render.render_preview(ctx, plantilla)
    assert sin != vista
    assert sin.copy(0, 0, sin.width(), sin.height() // 3) == vista.copy(
        0, 0, vista.width(), vista.height() // 3)


def test_no_recorta_ni_sobrescribe_si_falta_hueco(tmp_path):
    html = "<p>Texto muy largo</p>" * 100
    destino = tmp_path / "prueba.pdf"
    destino.write_bytes(b"anterior")
    info = {}
    render.render_preview_documento(html, info=info, postal="ricardo-elena")
    assert info["postal_no_cabe"]
    with pytest.raises(ValueError, match="No cabe"):
        render.render_pdf_documento(html, destino, postal="ricardo-elena")
    assert destino.read_bytes() == b"anterior"
    with pytest.raises(ValueError, match="disponible"):
        postales.imagen("../otra")


def test_selector_borrador_e_historial(tmp_path):
    from avisos.app import MainWindow
    w = MainWindow()
    try:
        w.cmb_plantilla.setCurrentIndex(w.cmb_plantilla.findData("cierre_anual"))
        assert w.cmb_postal.count() == 5
        assert not w._contexto().postal
        for i, clave in enumerate(postales.CATALOGO, 1):
            w.cmb_postal.setCurrentIndex(i)
            assert w._contexto().postal == clave
            assert w._serializar_borrador()["postal"] == clave
        w.cmb_postal.setCurrentIndex(0)
        w.chk_navidad.setChecked(True)
        w.cmb_postal.setCurrentIndex(w.cmb_postal.findData("ricardo-elena"))
        assert not w.chk_navidad.isChecked()
        assert templates.TEXTO_NAVIDAD_DEF not in w.editor.toPlainText()
        datos = w._serializar_borrador()
        w.cmb_postal.setCurrentIndex(0)
        w._restaurar_borrador(datos)
        assert w._contexto().postal == "ricardo-elena"
        w._carpeta_destino = str(tmp_path)
        pdf = w._guardar_pdf(mostrar_confirmacion=False)
        assert Path(pdf).exists()
        assert history.cargar()[-1].postal == "ricardo-elena"
        w.cmb_plantilla.setCurrentIndex(0)
        assert not w._contexto().postal
        w._restaurar_borrador({"plantilla_id": "cierre_anual", "navidad": True})
        assert w.chk_navidad.isChecked() and not w._contexto().postal
    finally:
        for timer in w.findChildren(QTimer):
            timer.stop()
        w.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
