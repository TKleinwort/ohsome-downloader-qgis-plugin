import json
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtNetwork import QNetworkRequest
from qgis.core import QgsBlockingNetworkRequest, QgsVectorLayer
from osgeo import gdal


class OhsomeDownloadManager:
    OHSOME_BASE_URL = "https://api.heigit.org/ohsome-api/v2"
    OHSOME_EXTRACTION_ENDPOINT = "extraction/features.parquet"
    OHSOME_QUALITY_BASE_URL = "https://api.heigit.org/ohsome-quality-api/v2"
    OHSOME_TOPICS_ENDPOINT = "metadata/topics"
    OHSOME_TEMPORAL_ENDPOINT = "https://api.heigit.org/ohsome-api/v2/metadata"

    def __init__(self):
        self._request_counter = 0

    def request_temporal_extent(self):
        request = QNetworkRequest(QUrl(self.OHSOME_TEMPORAL_ENDPOINT))
        request.setRawHeader(b"Accept", b"application/json")

        blocking_request = QgsBlockingNetworkRequest()
        error = blocking_request.get(request)
        if error != QgsBlockingNetworkRequest.ErrorCode.NoError:
            raise RuntimeError(f"Temporal extent request failed: {blocking_request.errorMessage()}")

        content = bytes(blocking_request.reply().content())
        return self._parse_temporal_extent(json.loads(content))

    def _parse_temporal_extent(self, payload: dict):
        extent = payload["temporalExtent"]
        latest = extent["end"]
        return latest

    def request_topics(self):
        complete_topic_url = f"{self.OHSOME_QUALITY_BASE_URL}/{self.OHSOME_TOPICS_ENDPOINT}"

        request = QNetworkRequest(QUrl(complete_topic_url))
        request.setRawHeader(b"Accept", b"application/json")
        request.setRawHeader(b"Accept-Language", b"en")

        blocking_request = QgsBlockingNetworkRequest()
        error = blocking_request.get(request)
        if error != QgsBlockingNetworkRequest.ErrorCode.NoError:
            raise RuntimeError(f"Topics request failed: {blocking_request.errorMessage()}")

        content = bytes(blocking_request.reply().content())
        return self._parse_topics_body(json.loads(content))

    def _parse_topics_body(self, payload: dict):
        return {
            key: {
                "name": topic["name"],
                "description": topic["description"],
                "filter": " ".join(topic["filter"].split()),
            }
            for key, topic in payload["result"].items()
            if key != "custom-topic"
        }

    def construct_request_body(
        self,
        extent: list,
        ohsome_topic: str,
        timestamp: str,
    ):
        request_body = {
            "aoi": extent,
            "filter": ohsome_topic,
            "time": timestamp,
            "clip": True,
        }
        return request_body

    def fetch_data(self, request_body, api_key):
        complete_url = f"{self.OHSOME_BASE_URL}/{self.OHSOME_EXTRACTION_ENDPOINT}"

        request = QNetworkRequest(QUrl(complete_url))
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        request.setRawHeader(b"accept", b"application/octet-stream")

        request.setRawHeader(b"authorization", api_key.encode("utf-8"))

        payload = json.dumps(request_body).encode("utf-8")

        blocking_request = QgsBlockingNetworkRequest()
        error = blocking_request.post(request, payload)
        if error != QgsBlockingNetworkRequest.ErrorCode.NoError:
            raise RuntimeError(f"Download failed: {blocking_request.errorMessage()}")

        return bytes(blocking_request.reply().content())

    def reply_to_layer(self, reply_data, layer_name):
        while True:
            self._request_counter += 1
            vsi_path = f"/vsimem/ohsome_temp_extraction{self._request_counter}.parquet"
            if gdal.VSIStatL(vsi_path) is None:
                break
        gdal.FileFromMemBuffer(vsi_path, reply_data)

        layer = QgsVectorLayer(vsi_path, layer_name, "ogr")
        if not layer.isValid():
            gdal.Unlink(vsi_path)
            raise RuntimeError("Could not read GeoParquet response; unlink vsimem.")

        layer.willBeDeleted.connect(lambda p=vsi_path: gdal.Unlink(p))

        return layer
