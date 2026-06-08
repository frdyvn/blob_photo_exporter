from PyQt5.QtWidgets import QAction
from PyQt5.QtGui import QIcon
from qgis.core import QgsApplication


class BlobPhotoExporter:

    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        self.action = QAction("Exporter photos (blob)", self.iface.mainWindow())
        self.action.setToolTip("Exporter les photos stockées dans un champ binaire")
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToVectorMenu("&Blob Photo Exporter", self.action)

    def unload(self):
        self.iface.removePluginVectorMenu("&Blob Photo Exporter", self.action)
        self.iface.removeToolBarIcon(self.action)
        del self.action

    def run(self):
        from .dialog import BlobPhotoExporterDialog
        dlg = BlobPhotoExporterDialog(self.iface.mainWindow())
        dlg.exec_()
