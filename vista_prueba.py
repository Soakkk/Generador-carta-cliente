"""Copia de evaluación con un perfil distinto al de la asesoría."""
import os
import sys
from pathlib import Path


def demo() -> int:
    base = Path(os.environ["LOCALAPPDATA"]) / "AvisosEMarin_PruebaPanel"
    base.mkdir(exist_ok=True)
    os.environ["APPDATA"] = str(base / "Perfil")
    os.environ["LOCALAPPDATA"] = str(base / "Local")
    from PySide6.QtWidgets import QApplication, QLabel, QMessageBox
    from avisos import config, log, draft
    from avisos.app import MainWindow
    from avisos.tema_ui import aplicar_tema

    class Prueba(MainWindow):
        def _buscar_actualizaciones_manual(self):
            QMessageBox.information(self, "Prueba local", "Las actualizaciones están desactivadas en esta prueba.")

        def _comprobar_actualizacion_periodica(self):
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("Prueba del panel de avisos")
    app.setOrganizationName(config.ORG_NAME)
    aplicar_tema(app)
    log.configurar()
    log.instalar_excepthook()
    inicial = not draft.leer_borrador()
    w = Prueba()
    w.setWindowTitle("PRUEBA LOCAL   ·   Avisos Asesoría E. Marín")
    w._comprobacion_inicial_hecha = True
    w._timer_actualizaciones.stop()
    w.findChild(QLabel, "marcaSubtitulo").setText("Prueba local · Datos separados")
    if inicial:
        w.cmb_plantilla.setCurrentIndex(w.cmb_plantilla.findData("cierre_anual"))
        w.cmb_postal.setCurrentIndex(2)
        w._carpeta_destino = str(base / "PDF de prueba")
        w._actualizar_destino_ui()
    w.showMaximized()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(demo())
