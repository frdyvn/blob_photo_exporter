import os
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QPushButton, QFileDialog,
    QProgressBar, QMessageBox, QDialogButtonBox
)
from PyQt5.QtCore import Qt
from qgis.core import QgsProject, QgsVectorLayer


class BlobPhotoExporterDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Blob Photo Exporter")
        self.setMinimumWidth(450)
        self._build_ui()
        self._populate_layers()

    def _build_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        # --- 1. Couche ---
        layout.addWidget(QLabel("<b>1. Couche source</b>"))
        self.cb_layer = QComboBox()
        self.cb_layer.currentIndexChanged.connect(self._on_layer_changed)
        layout.addWidget(self.cb_layer)

        # --- 2. Champ blob ---
        layout.addWidget(QLabel("<b>2. Champ binaire (blob)</b>"))
        self.cb_field = QComboBox()
        layout.addWidget(self.cb_field)

        # --- 3. Champ nom de fichier ---
        layout.addWidget(QLabel("<b>3. Champ pour nommer les fichiers</b> (optionnel — laissez vide pour utiliser l'ID)"))
        self.cb_name_field = QComboBox()
        layout.addWidget(self.cb_name_field)

        # --- 4. Dossier de destination ---
        layout.addWidget(QLabel("<b>4. Dossier de destination</b>"))
        folder_layout = QHBoxLayout()
        self.le_folder = QLineEdit()
        self.le_folder.setPlaceholderText("Choisir un dossier...")
        btn_browse = QPushButton("Parcourir...")
        btn_browse.clicked.connect(self._browse_folder)
        folder_layout.addWidget(self.le_folder)
        folder_layout.addWidget(btn_browse)
        layout.addLayout(folder_layout)

        # --- Barre de progression ---
        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # --- Boutons OK / Annuler ---
        self.btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.btn_box.button(QDialogButtonBox.Ok).setText("Exporter")
        self.btn_box.accepted.connect(self._export)
        self.btn_box.rejected.connect(self.reject)
        layout.addWidget(self.btn_box)

        self.setLayout(layout)

    def _populate_layers(self):
        self.cb_layer.clear()
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsVectorLayer):
                self.cb_layer.addItem(layer.name(), layer)
        self._on_layer_changed()

    def _on_layer_changed(self):
        self.cb_field.clear()
        self.cb_name_field.clear()
        self.cb_name_field.addItem("— ID interne —", None)

        layer = self.cb_layer.currentData()
        if layer is None:
            return

        for field in layer.fields():
            type_name = field.typeName().lower()
            # Champs binaires potentiels
            if type_name in ("blob", "binary", "bytea"):
                self.cb_field.addItem(field.name(), field.name())

        # Tous les champs pour le nommage
        for field in layer.fields():
            self.cb_name_field.addItem(field.name(), field.name())

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choisir le dossier de destination")
        if folder:
            self.le_folder.setText(folder)

    def _export(self):
        layer = self.cb_layer.currentData()
        field_name = self.cb_field.currentData()
        name_field = self.cb_name_field.currentData()  # None = ID interne
        output_dir = self.le_folder.text().strip()

        # Validations
        if layer is None:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner une couche.")
            return
        if not field_name:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un champ binaire.")
            return
        if not output_dir:
            QMessageBox.warning(self, "Erreur", "Veuillez choisir un dossier de destination.")
            return

        os.makedirs(output_dir, exist_ok=True)

        features = list(layer.getFeatures())
        total = len(features)
        self.progress.setMaximum(total)
        self.progress.setValue(0)
        self.progress.setVisible(True)
        self.btn_box.setEnabled(False)

        count = 0
        errors = 0

        for i, feature in enumerate(features):
            self.progress.setValue(i + 1)

            val = feature[field_name]
            if val is None:
                continue

            # Convertir QByteArray ou bytes
            try:
                if hasattr(val, 'data'):
                    data = val.data()
                elif isinstance(val, (bytes, bytearray)):
                    data = bytes(val)
                else:
                    continue
            except Exception:
                errors += 1
                continue

            if not data:
                continue

            # Détecter le format
            if data[:3] == b'\xff\xd8\xff':
                ext = "jpg"
            elif data[:8] == b'\x89PNG\r\n\x1a\n':
                ext = "png"
            elif data[:4] in (b'GIF8', b'GIF9'):
                ext = "gif"
            else:
                ext = "bin"

            # Nom du fichier
            if name_field:
                base = str(feature[name_field]).strip()
                base = "".join(c for c in base if c.isalnum() or c in (' ', '_', '-')).strip()
                if not base:
                    base = str(feature.id())
            else:
                base = str(feature.id())

            # Éviter les doublons
            filepath = os.path.join(output_dir, f"{base}.{ext}")
            if os.path.exists(filepath):
                filepath = os.path.join(output_dir, f"{base}_{feature.id()}.{ext}")

            try:
                with open(filepath, "wb") as f:
                    f.write(data)
                count += 1
            except Exception as e:
                errors += 1

        self.progress.setVisible(False)
        self.btn_box.setEnabled(True)

        msg = f"{count} photo(s) exportée(s) dans :\n{output_dir}"
        if errors:
            msg += f"\n\n{errors} erreur(s) ignorée(s)."
        QMessageBox.information(self, "Export terminé", msg)
        self.accept()
