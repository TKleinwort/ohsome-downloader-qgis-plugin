import os
import json
from pathlib import Path
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog
from qgis.core import QgsCoordinateReferenceSystem, QgsProject, QgsSettings
from qgis.PyQt.QtCore import QDate, Qt
from qgis.PyQt.QtGui import QPixmap
from ..core.ohsome_download_manager import OhsomeDownloadManager

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), "ohsome_dialog.ui"))
logo_path = Path(__file__).resolve().parent.parent / "resources" / "img" / "ohsome-logo.svg"


class OhsomeDialog(QDialog, FORM_CLASS):
    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.iface = iface
        self.manager = OhsomeDownloadManager()
        self.latest_timestamp = None
        self.show_latest_timestamp()
        self.get_topics()
        self.LabelLogo.setPixmap(QPixmap(str(logo_path)))

        self.LineEditApiKey.setText(QgsSettings().value("ohsome/api_key", ""))
        self.LabelLatestTimestamp.setText(
            f"{self.latest_timestamp.replace('T', ' ').replace('Z', ' UTC')}"
        )
        self.ExtentWidget.setMapCanvas(self.iface.mapCanvas())
        self.ExtentWidget.setOutputCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
        self.ExtentWidget.setCurrentExtent(
            self.iface.mapCanvas().extent(),
            self.iface.mapCanvas().mapSettings().destinationCrs(),
        )

        self.PushButtonDownload.clicked.connect(self.pushed_download)
        self.PushButtonClose.clicked.connect(self.close)

    def show_latest_timestamp(self):
        try:
            self.latest_timestamp = self.manager.request_temporal_extent()
        except RuntimeError as error:
            self.label_latest_timestamp.setText("Latest data: unavailable")
            self.iface.messageBar().pushWarning("Ohsome Downloader", str(error))
            return

    def get_topics(self):
        settings = QgsSettings()
        today = QDate.currentDate().toString(Qt.DateFormat.ISODate)

        if settings.value("ohsome/topics_date", "") != today:
            try:
                topics = self.manager.request_topics()
                settings.setValue("ohsome/topics", json.dumps(topics))
                settings.setValue("ohsome/topics_date", today)
            except RuntimeError:
                pass

        topics = json.loads(settings.value("ohsome/topics", "{}"))
        self.ComboBoxTopic.clear()
        for topic in sorted(topics.values(), key=lambda t: t["name"]):
            self.ComboBoxTopic.addItem(topic["name"], topic["filter"])
            self.ComboBoxTopic.setItemData(
                self.ComboBoxTopic.count() - 1,
                topic["description"],
                Qt.ItemDataRole.ToolTipRole,
            )

    def get_extent(self):
        extent = self.ExtentWidget.outputExtent()
        if extent.isNull() or extent.isEmpty():
            raise ValueError("Please select a valid Extent!")
        return [extent.xMinimum(), extent.yMinimum(), extent.xMaximum(), extent.yMaximum()]

    def pushed_download(self):
        try:
            api_key_entry = self.LineEditApiKey.text().strip()
            if not api_key_entry:
                raise ValueError("Please enter a valid ohsome API key!")
            QgsSettings().setValue("ohsome/api_key", api_key_entry or "")

            selected_extent = self.get_extent()
            selected_topic = self.ComboBoxTopic.currentData()
            if not selected_topic:
                raise ValueError("Please select a ohsome topic!")

            latest = self.latest_timestamp

            request_body = self.manager.construct_request_body(
                extent=selected_extent, ohsome_topic=selected_topic, timestamp=latest
            )
            data = self.manager.fetch_data(request_body=request_body, api_key=api_key_entry)

            topic_name = self.ComboBoxTopic.currentText()
            layer = self.manager.reply_to_layer(
                data, layer_name=f"{topic_name} ({latest.split('T')[0]})"
            )
            QgsProject.instance().addMapLayer(layer)

        except ValueError as exc:
            self.iface.messageBar().pushCritical("ohsome", str(exc))
