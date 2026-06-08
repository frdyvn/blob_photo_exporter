def classFactory(iface):
    from .blob_photo_exporter import BlobPhotoExporter
    return BlobPhotoExporter(iface)
