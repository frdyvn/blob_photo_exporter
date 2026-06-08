# Blob Photo Exporter — QGIS Plugin

A QGIS plugin to extract photos stored as binary blobs (BLOB fields) from vector layers into individual image files.

## Use case

Some field survey apps store photos directly inside the GeoPackage as binary data (BLOB). This plugin lets you extract all those photos to a folder in one click.

**Confirmed working with:**
- ✅ [SW Maps](https://www.softwel.com.np/sw-maps/) (Android field survey app)

## Features

- Select any vector layer in the current QGIS project
- Automatically filters fields to show only binary (BLOB) types
- Choose a field to use as the output filename (optional — falls back to feature ID)
- Choose the destination folder
- Progress bar during export
- Auto-detects image format (JPEG, PNG, GIF)

## Installation

### From QGIS Plugin Manager *(coming soon)*

### Manual installation

1. Download or clone this repository
2. Copy the `blob_photo_exporter` folder into your QGIS plugins directory:
   - Windows: `C:\Users\<you>\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\`
   - Linux: `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - macOS: `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/`
3. In QGIS: **Plugins > Manage and Install Plugins > Installed** → enable **Blob Photo Exporter**

## Usage

Go to **Vector > Blob Photo Exporter > Export photos (blob)**

1. Select the layer containing the blob field
2. Select the binary field
3. (Optional) Select a field to use as filename
4. Choose the destination folder
5. Click **Export**

## Requirements

- QGIS 3.0+
- Python 3

## License

GNU General Public License v2 or later

## Author

Frédérick YVONNE — [CEN Nouvelle-Aquitaine](https://www.cen-nouvelle-aquitaine.org)
