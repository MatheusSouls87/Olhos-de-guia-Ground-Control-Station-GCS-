"""
Arquivo: map_widget.py
Descrição: Componente visual responsável pela exibição do mapa.
Responsabilidade: Exibir o mapa, os pontos de passagem e a rota planejada.
Projeto: Olhos de Águia
"""

import json
from PySide6.QtCore import QObject, QUrl, Signal, Slot
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QVBoxLayout, QWidget


class MapBridge(QObject):
    waypointMoved = Signal(int, float, float)

    @Slot(int, float, float)
    def reportWaypointMove(self, index, lat, lng):
        self.waypointMoved.emit(index, lat, lng)


class MapVisualization(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.on_waypoints_updated = None
        self.current_waypoints = []
        self._map_loaded = False
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.map_view = QWebEngineView()
        self.map_view.loadFinished.connect(self._on_map_load_finished)

        self.channel = QWebChannel()
        self.bridge = MapBridge()
        self.bridge.waypointMoved.connect(self.handle_waypoint_dragged)
        self.channel.registerObject("bridge", self.bridge)
        self.map_view.page().setWebChannel(self.channel)

        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <script src="qrc:///qtwebchannel/qwebchannel.js"></script>
            <style>
                html, body, #map {
                height: 100%;
                margin: 0;
                padding: 0;
                background: #0B0E14;
            }
            .waypoint-badge {
                background-color: #087BFF;
                color: #FFFFFF;
                border: 2px solid #58DFFF;
                border-radius: 50%;
                text-align: center;
                font-weight: 700;
                font-size: 12px;
                line-height: 24px;
                box-shadow: 0 0 10px rgba(8, 123, 255, 0.65);
            }
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                var map = L.map('map').setView([-8.0476, -34.8770], 13);

                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                    maxZoom: 19,
                    attribution: '&copy; OpenStreetMap contributors'
                }).addTo(map);

                var markers = [];
                var polyline = L.polyline([], {color: '#087BFF', weight: 4, opacity: 0.95}).addTo(map);
                var bridge = null;

                if (typeof QWebChannel !== "undefined" && typeof qt !== "undefined" && qt.webChannelTransport) {
                    new QWebChannel(qt.webChannelTransport, function(channel) {
                        bridge = channel.objects.bridge;
                    });
                }

                function setRoute(waypointCoords) {
                    markers.forEach(m => map.removeLayer(m));
                    markers = [];

                    var latLngs = [];

                    waypointCoords.forEach((pt, index) => {
                        var latLng = [pt.lat, pt.lng];
                        latLngs.push(latLng);

                        var numberedIcon = L.divIcon({
                            className: 'custom-div-icon',
                            html: '<div class="waypoint-badge">' + (index + 1) + '</div>',
                            iconSize: [28, 28],
                            iconAnchor: [14, 14]
                        });

                        var marker = L.marker(latLng, {
                            draggable: true,
                            icon: numberedIcon
                        }).addTo(map).bindPopup("Waypoint " + (index + 1));

                        // Stream real-time coordinates to Python while dragging
                        marker.on('drag', function() {
                            var pos = marker.getLatLng();
                            if (bridge) {
                                bridge.reportWaypointMove(index, pos.lat, pos.lng);
                            }
                            var currentLatLngs = markers.map(m => [m.getLatLng().lat, m.getLatLng().lng]);
                            polyline.setLatLngs(currentLatLngs);
                        });

                        markers.push(marker);
                    });

                    polyline.setLatLngs(latLngs);
                }

                function getCurrentMapState() {
                    var currentMarkers = markers.map(m => ({
                        lat: m.getLatLng().lat,
                        lng: m.getLatLng().lng
                    }));
                    var center = map.getCenter();
                    return JSON.stringify({
                        markers: currentMarkers,
                        center: { lat: center.lat, lng: center.lng }
                    });
                }
            </script>
        </body>
        </html>
        """
        self.map_view.setHtml(html_content, QUrl("qrc:/"))
        layout.addWidget(self.map_view)

    def _on_map_load_finished(self, ok):
        self._map_loaded = bool(ok)
        if self._map_loaded and self.current_waypoints:
            self._push_route_to_js(self.current_waypoints)
            first = self.current_waypoints[0]
            self.map_view.page().runJavaScript(
                f"map.setView([{first['lat']}, {first['lng']}], map.getZoom());"
            )

    def handle_waypoint_dragged(self, index, lat, lng):
        if 0 <= index < len(self.current_waypoints):
            self.current_waypoints[index] = {"lat": lat, "lng": lng}
            if self.on_waypoints_updated:
                self.on_waypoints_updated(self.current_waypoints)

    def add_waypoint(self):
        script = "getCurrentMapState();"
        self.map_view.page().runJavaScript(script, self._handle_add_waypoint)

    def _handle_add_waypoint(self, result):
        if result:
            data = json.loads(result)
            self.current_waypoints = data["markers"]
            center = data["center"]

            self.current_waypoints.append({"lat": center["lat"], "lng": center["lng"]})
            self._sync_route(self.current_waypoints)

    def remove_waypoint(self):
        script = "getCurrentMapState();"
        self.map_view.page().runJavaScript(script, self._handle_remove_waypoint)

    def _handle_remove_waypoint(self, result):
        if result:
            data = json.loads(result)
            self.current_waypoints = data["markers"]

            if self.current_waypoints:
                self.current_waypoints.pop()
                self._sync_route(self.current_waypoints)

    def _push_route_to_js(self, waypoints):
        js_data = json.dumps(waypoints)
        script = f"setRoute({js_data});"
        self.map_view.page().runJavaScript(script)

    def _sync_route(self, waypoints):
        self.current_waypoints = waypoints
        if self._map_loaded:
            self._push_route_to_js(waypoints)

        if self.on_waypoints_updated:
            self.on_waypoints_updated(waypoints)

    def get_mission_data(self):
        return [
            {"lat": float(pt["lat"]), "lng": float(pt["lng"])}
            for pt in self.current_waypoints
            if isinstance(pt, dict) and "lat" in pt and "lng" in pt
        ]

    def load_mission_data(self, waypoints):
        if not isinstance(waypoints, list):
            raise ValueError("A lista de waypoints deve ser uma lista.")

        normalized = []
        for idx, item in enumerate(waypoints):
            if not isinstance(item, dict):
                raise ValueError(f"Waypoint na posição {idx} deve ser um objeto.")
            if "lat" not in item or "lng" not in item:
                raise ValueError(f"Waypoint na posição {idx} sem 'lat' ou 'lng'.")
            try:
                lat = float(item["lat"])
                lng = float(item["lng"])
            except (TypeError, ValueError):
                raise ValueError(f"Coordenadas inválidas no waypoint {idx}.")
            if not (-90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0):
                raise ValueError(f"Coordenadas fora do intervalo no waypoint {idx}.")
            normalized.append({"lat": lat, "lng": lng})

        self._sync_route(normalized)
        if self._map_loaded and normalized:
            first = normalized[0]
            self.map_view.page().runJavaScript(
                f"map.setView([{first['lat']}, {first['lng']}], map.getZoom());"
            )