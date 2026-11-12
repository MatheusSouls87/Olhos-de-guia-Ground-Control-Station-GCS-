"""
Arquivo: map_widget.py
Descrição: Componente visual responsável pela exibição do mapa.
Responsabilidade: Exibir o mapa, os pontos de passagem e a rota planejada.
Projeto: Olhos de Águia
"""

import json
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Slot, QObject, Signal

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
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.map_view = QWebEngineView()
        
        from PySide6.QtWebChannel import QWebChannel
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

                new QWebChannel(qt.webChannelTransport, function(channel) {
                    bridge = channel.objects.bridge;
                });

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
        self.map_view.setHtml(html_content)
        layout.addWidget(self.map_view)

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

    def _sync_route(self, waypoints):
        self.current_waypoints = waypoints
        js_data = json.dumps(waypoints)
        script = f"setRoute({js_data});"
        self.map_view.page().runJavaScript(script)
        
        if self.on_waypoints_updated:
            self.on_waypoints_updated(waypoints)