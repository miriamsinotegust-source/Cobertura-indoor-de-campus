"""
Interpolación espacial para mapeo de cobertura.
Genera mapas de nivel de señal usando kriging y otros métodos.
"""

import numpy as np
from scipy.interpolate import griddata
from sklearn.neighbors import KNeighborsRegressor
from typing import Tuple, Dict, List
import json


class CoverageInterpolation:
    """Interpolación de cobertura a partir de puntos de medida."""
    
    @staticmethod
    def create_coverage_map(measurement_points: List[Dict],
                          grid_resolution_m: float = 5,
                          bounds: Tuple = None,
                          method: str = 'linear') -> Dict:
        """
        Crea un mapa de cobertura interpolado.
        
        Args:
            measurement_points: Lista de diccionarios con:
                - 'x': coordenada X en m
                - 'y': coordenada Y en m
                - 'z': coordenada Z (planta) en m
                - 'power_dbm': potencia recibida en dBm
            grid_resolution_m: Resolución de la malla en m
            bounds: (x_min, x_max, y_min, y_max), si None se calcula automático
            method: 'linear', 'nearest', 'cubic'
            
        Returns:
            Diccionario con:
                - 'X': array de coordenadas X
                - 'Y': array de coordenadas Y
                - 'Z': array interpolado de potencias
                - 'grid_info': información de la malla
        """
        
        if not measurement_points:
            return None
        
        # Extraer coordenadas y valores
        points = np.array([[p['x'], p['y']] for p in measurement_points])
        values = np.array([p['power_dbm'] for p in measurement_points])
        
        # Calcular bounds si no se proporcionan
        if bounds is None:
            x_min, x_max = points[:, 0].min() - 10, points[:, 0].max() + 10
            y_min, y_max = points[:, 1].min() - 10, points[:, 1].max() + 10
        else:
            x_min, x_max, y_min, y_max = bounds
        
        # Crear malla regular
        x = np.arange(x_min, x_max, grid_resolution_m)
        y = np.arange(y_min, y_max, grid_resolution_m)
        X, Y = np.meshgrid(x, y)
        
        # Interpolar usando scipy
        Z = griddata(points, values, (X, Y), method=method, fill_value=np.nan)
        
        return {
            'X': X,
            'Y': Y,
            'Z': Z,
            'original_points': points,
            'original_values': values,
            'method': method,
            'grid_resolution_m': grid_resolution_m,
            'bounds': (x_min, x_max, y_min, y_max),
        }
    
    @staticmethod
    def knn_interpolation(measurement_points: List[Dict],
                         query_points: List[Tuple],
                         n_neighbors: int = 3) -> np.ndarray:
        """
        Interpola usando k-vecinos más cercanos en 3D.
        
        Args:
            measurement_points: Puntos de medida con x, y, z, power_dbm
            query_points: Lista de puntos (x, y, z) para interpolar
            n_neighbors: Número de vecinos a considerar
            
        Returns:
            Array de potencias interpoladas
        """
        
        points_3d = np.array([[p['x'], p['y'], p.get('z', 0)] 
                             for p in measurement_points])
        values = np.array([p['power_dbm'] for p in measurement_points])
        
        knn = KNeighborsRegressor(n_neighbors=n_neighbors, weights='distance')
        knn.fit(points_3d, values)
        
        query_array = np.array(query_points)
        if query_array.ndim == 1:
            query_array = query_array.reshape(1, -1)
        
        predictions = knn.predict(query_array)
        
        return predictions
    
    @staticmethod
    def coverage_contours(coverage_map: Dict) -> Dict:
        """
        Extrae contornos de cobertura (isocontours).
        
        Args:
            coverage_map: Salida de create_coverage_map
            
        Returns:
            Diccionario con contornos por umbral
        """
        import matplotlib.pyplot as plt
        
        X = coverage_map['X']
        Z = coverage_map['Z']
        
        thresholds = {
            'excellent': -85,
            'good': -95,
            'fair': -105,
            'poor': -115,
        }
        
        contours = {}
        
        for label, threshold in thresholds.items():
            mask = Z >= threshold
            contours[label] = {
                'threshold_dbm': threshold,
                'coverage_percentage': np.sum(~np.isnan(Z) & mask) / np.sum(~np.isnan(Z)) * 100
            }
        
        return contours
    
    @staticmethod
    def calculate_coverage_holes(coverage_map: Dict,
                                threshold_dbm: float = -100) -> Dict:
        """
        Identifica áreas sin cobertura (coverage holes).
        
        Args:
            coverage_map: Salida de create_coverage_map
            threshold_dbm: Umbral mínimo
            
        Returns:
            Información sobre áreas sin cobertura
        """
        Z = coverage_map['Z']
        
        no_coverage = Z < threshold_dbm
        coverage_holes = np.sum(no_coverage) / Z.size * 100
        
        return {
            'threshold_dbm': threshold_dbm,
            'coverage_hole_percentage': coverage_holes,
            'has_coverage_gaps': coverage_holes > 0,
            'num_cells_uncovered': np.sum(no_coverage),
        }


class SpatialAnalysis:
    """Análisis espacial del edificio."""
    
    @staticmethod
    def get_point_info(x: float, y: float, z: float, 
                      floor_plan: Dict) -> Dict:
        """
        Obtiene información del punto (ubicación en edificio, etc).
        
        Args:
            x, y, z: Coordenadas del punto
            floor_plan: Información del plano del edificio
            
        Returns:
            Información sobre el punto
        """
        # Determinar en qué zona/habitación está el punto
        zones = floor_plan.get('zones', [])
        
        point_zone = None
        for zone in zones:
            if 'bounds' in zone:
                x_min, x_max, y_min, y_max = zone['bounds']
                if x_min <= x <= x_max and y_min <= y <= y_max:
                    point_zone = zone['name']
                    break
        
        # Determinar planta
        floor = floor_plan.get('floors', [])
        point_floor = None
        for f in floor:
            if f['z_min'] <= z <= f['z_max']:
                point_floor = f['name']
                break
        
        return {
            'x': x,
            'y': y,
            'z': z,
            'zone': point_zone or 'unknown',
            'floor': point_floor or 'unknown',
        }
    
    @staticmethod
    def distance_to_nearest_antenna(x: float, y: float, z: float,
                                   antennas: List[Dict]) -> Tuple[float, int]:
        """
        Calcula distancia a antena más cercana.
        
        Args:
            x, y, z: Coordenadas del punto
            antennas: Lista de antenas con x, y, z
            
        Returns:
            (distancia_m, índice_antena)
        """
        if not antennas:
            return float('inf'), -1
        
        distances = []
        for i, antenna in enumerate(antennas):
            d = np.sqrt((x - antenna['x'])**2 + 
                       (y - antenna['y'])**2 + 
                       (z - antenna['z'])**2)
            distances.append(d)
        
        min_distance = min(distances)
        min_idx = distances.index(min_distance)
        
        return min_distance, min_idx


class GeoJSONExporter:
    """Exporta datos de cobertura a formato GeoJSON para QGIS."""
    
    @staticmethod
    def export_measurement_points(measurement_points: List[Dict],
                                 filename: str) -> str:
        """
        Exporta puntos de medida a GeoJSON.
        
        Args:
            measurement_points: Lista de puntos medidos
            filename: Nombre del archivo de salida
            
        Returns:
            String GeoJSON
        """
        features = []
        
        for i, point in enumerate(measurement_points):
            feature = {
                'type': 'Feature',
                'properties': {
                    'id': i,
                    'power_dbm': point['power_dbm'],
                    'location': point.get('location', 'unknown'),
                    'floor': point.get('floor', 0),
                    'zone': point.get('zone', ''),
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [point['x'], point['y']]
                }
            }
            features.append(feature)
        
        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        with open(filename, 'w') as f:
            json.dump(geojson, f, indent=2)
        
        return json.dumps(geojson, indent=2)
    
    @staticmethod
    def export_coverage_zones(coverage_map: Dict,
                             thresholds: Dict,
                             crs: str = 'EPSG:4326') -> str:
        """
        Exporta zonas de cobertura a GeoJSON.
        
        Args:
            coverage_map: Salida de create_coverage_map
            thresholds: Diccionario de umbrales y colores
            crs: Sistema de referencia de coordenadas
            
        Returns:
            String GeoJSON
        """
        # Simplificado: crear rectángulos por zona de cobertura
        features = []
        
        X = coverage_map['X']
        Y = coverage_map['Y']
        Z = coverage_map['Z']
        
        for label, threshold in thresholds.items():
            mask = Z >= threshold
            if np.any(mask):
                feature = {
                    'type': 'Feature',
                    'properties': {
                        'coverage_zone': label,
                        'threshold_dbm': threshold,
                        'percentage': np.sum(mask) / mask.size * 100
                    },
                    'geometry': {
                        'type': 'MultiPoint',
                        'coordinates': [[X[i, j], Y[i, j]] 
                                      for i in range(X.shape[0]) 
                                      for j in range(X.shape[1]) 
                                      if mask[i, j]]
                    }
                }
                features.append(feature)
        
        geojson = {
            'type': 'FeatureCollection',
            'crs': {'type': 'name', 'properties': {'name': crs}},
            'features': features
        }
        
        return json.dumps(geojson, indent=2)
    
    @staticmethod
    def export_das_network(das_nodes: List[Dict],
                          coverage_area: Dict,
                          filename: str) -> str:
        """
        Exporta topología DAS a GeoJSON.
        
        Args:
            das_nodes: Lista de nodos DAS con x, y, z
            coverage_area: Área de cobertura
            filename: Archivo de salida
            
        Returns:
            String GeoJSON con nodos y conexiones
        """
        features = []
        
        # Nodos
        for i, node in enumerate(das_nodes):
            feature = {
                'type': 'Feature',
                'properties': {
                    'type': 'DAS_node',
                    'node_id': i,
                    'coverage_radius_m': node.get('coverage_radius_m', 30),
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [node['x'], node['y']]
                }
            }
            features.append(feature)
        
        # Conexiones entre nodos
        for i in range(len(das_nodes)):
            for j in range(i + 1, len(das_nodes)):
                feature = {
                    'type': 'Feature',
                    'properties': {
                        'type': 'DAS_link',
                        'from_node': i,
                        'to_node': j,
                    },
                    'geometry': {
                        'type': 'LineString',
                        'coordinates': [
                            [das_nodes[i]['x'], das_nodes[i]['y']],
                            [das_nodes[j]['x'], das_nodes[j]['y']]
                        ]
                    }
                }
                features.append(feature)
        
        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        with open(filename, 'w') as f:
            json.dump(geojson, f, indent=2)
        
        return json.dumps(geojson, indent=2)
