"""
Modelos de propagación y cálculo de pérdidas de trayecto.
Incluye modelos de espacio libre, atenuación por distancia y penetración indoor.
"""

import numpy as np
from typing import Dict, Tuple

class FreeSpaceLoss:
    """Calcula la pérdida de espacio libre (Friis)."""
    
    @staticmethod
    def calculate(distance_m: float, frequency_mhz: float) -> float:
        """
        Calcula la pérdida de espacio libre en dB.
        
        Args:
            distance_m: Distancia en metros
            frequency_mhz: Frecuencia en MHz
            
        Returns:
            Pérdida en dB
        """
        if distance_m <= 0:
            return 0
        
        # Convertir a metros y GHz para la fórmula
        distance_km = distance_m / 1000
        frequency_ghz = frequency_mhz / 1000
        
        # Fórmula de Friis: L = 20*log10(d) + 20*log10(f) + 32.45
        loss_db = 20 * np.log10(distance_m) + 20 * np.log10(frequency_mhz) - 27.55
        
        return loss_db


class OutdoorPropagation:
    """Modelo de propagación outdoor Hata-COST231."""
    
    @staticmethod
    def hata_urban(distance_m: float, frequency_mhz: float, 
                   tx_height_m: float = 25, rx_height_m: float = 1.5) -> float:
        """
        Modelo Hata para entorno urbano.
        
        Args:
            distance_m: Distancia en km (se convierte internamente)
            frequency_mhz: Frecuencia en MHz (150-1500 MHz)
            tx_height_m: Altura de la antena transmisora en m
            rx_height_m: Altura del receptor en m
            
        Returns:
            Pérdida de propagación en dB
        """
        distance_km = distance_m / 1000
        
        # Limitaciones del modelo
        if distance_km < 0.001:
            distance_km = 0.001
        if distance_km > 20:
            distance_km = 20
        
        # Coeficiente de altura del receptor
        a_rx = (1.1 * np.log10(frequency_mhz) - 0.7) * rx_height_m - \
               (1.56 * np.log10(frequency_mhz) - 0.8)
        
        # Modelo Hata urbano
        l50 = 69.55 + 26.16 * np.log10(frequency_mhz) - 13.82 * np.log10(tx_height_m) - a_rx + \
              (44.9 - 6.55 * np.log10(tx_height_m)) * np.log10(distance_km)
        
        return l50
    
    @staticmethod
    def cost231_hata(distance_m: float, frequency_mhz: float,
                     tx_height_m: float = 25, rx_height_m: float = 1.5,
                     environment: str = 'urban') -> float:
        """
        Extensión COST231 del modelo Hata (hasta 2000 MHz).
        
        Args:
            distance_m: Distancia en metros
            frequency_mhz: Frecuencia en MHz (800-2000 MHz)
            tx_height_m: Altura de antena TX en m
            rx_height_m: Altura del receptor en m
            environment: 'urban', 'suburban', 'open'
            
        Returns:
            Pérdida de propagación en dB
        """
        distance_km = distance_m / 1000
        
        if distance_km < 0.001:
            distance_km = 0.001
        if distance_km > 20:
            distance_km = 20
        
        # Coeficiente de altura receptor
        a_rx = (1.1 * np.log10(frequency_mhz) - 0.7) * rx_height_m - \
               (1.56 * np.log10(frequency_mhz) - 0.8)
        
        # Pérdida base Hata
        l50 = 69.55 + 26.16 * np.log10(frequency_mhz) - 13.82 * np.log10(tx_height_m) - a_rx + \
              (44.9 - 6.55 * np.log10(tx_height_m)) * np.log10(distance_km)
        
        # Corrección COST231
        cm = 0  # Urbano
        if environment == 'suburban':
            cm = -5
        elif environment == 'open':
            cm = -35
        
        l50 += cm
        
        return l50


class IndoorPenetration:
    """Cálculo de penetración de señal outdoor a indoor."""
    
    # Pérdidas típicas por material (dB)
    MATERIAL_LOSSES = {
        'brick_wall': 3.0,          # Pared de ladrillo
        'concrete_wall': 5.0,       # Pared de hormigón
        'reinforced_concrete_wall': 8.0,  # Pared hormigón armado
        'glass': 2.0,               # Cristal
        'metal_frame': 10.0,        # Marco metálico
        'tile': 2.5,                # Azulejos
        'insulation': 6.0,          # Aislamiento
    }
    
    @staticmethod
    def facade_loss(frequency_mhz: float, material: str = 'concrete_wall',
                   incidence_angle: float = 0) -> float:
        """
        Calcula la pérdida de penetración por fachada.
        
        Args:
            frequency_mhz: Frecuencia en MHz
            material: Tipo de material
            incidence_angle: Ángulo de incidencia en grados (0-90)
            
        Returns:
            Pérdida en dB
        """
        base_loss = IndoorPenetration.MATERIAL_LOSSES.get(material, 5.0)
        
        # Corrección por frecuencia
        frequency_factor = 1 + 0.002 * (frequency_mhz - 1800)
        
        # Corrección por ángulo de incidencia (peor a incidencia rasante)
        if incidence_angle > 45:
            angle_factor = 1 + 0.1 * (incidence_angle - 45)
        else:
            angle_factor = 1
        
        loss_db = base_loss * frequency_factor * angle_factor
        
        # Limitar pérdida máxima
        return min(loss_db, 25.0)
    
    @staticmethod
    def internal_walls_loss(num_walls: int, wall_type: str = 'brick_wall',
                          frequency_mhz: float = 1800) -> float:
        """
        Calcula la pérdida por atravesar paredes interiores.
        
        Args:
            num_walls: Número de paredes a atravesar
            wall_type: Tipo de pared (brick_wall, concrete_wall, etc.)
            frequency_mhz: Frecuencia en MHz
            
        Returns:
            Pérdida total en dB
        """
        base_loss = IndoorPenetration.MATERIAL_LOSSES.get(wall_type, 3.0)
        
        # Pérdida total (no simplemente suma, tiene logaritmo)
        total_loss = num_walls * base_loss * (1 + 0.0005 * (frequency_mhz - 1800))
        
        return total_loss
    
    @staticmethod
    def floor_ceiling_loss(num_floors: int, floor_type: str = 'concrete',
                          frequency_mhz: float = 1800) -> float:
        """
        Calcula la pérdida por atravesar forjados/techos.
        
        Args:
            num_floors: Número de forjados a atravesar
            floor_type: 'concrete' (12-18 dB), 'steel' (15-20 dB), 'wood' (3-5 dB)
            frequency_mhz: Frecuencia en MHz
            
        Returns:
            Pérdida total en dB
        """
        loss_per_floor = {
            'concrete': 15.0,   # Valor medio
            'steel': 18.0,      # Acero
            'wood': 4.0,        # Madera
        }
        
        base_loss = loss_per_floor.get(floor_type, 15.0)
        
        # Corrección por frecuencia
        frequency_factor = 1 + 0.001 * (frequency_mhz - 1800)
        
        total_loss = num_floors * base_loss * frequency_factor
        
        return total_loss


class PathLossCalculator:
    """Calculadora completa de pérdida de trayecto incluyendo penetración."""
    
    def __init__(self):
        self.outdoor_model = OutdoorPropagation()
        self.indoor_model = IndoorPenetration()
        self.freespace = FreeSpaceLoss()
    
    def calculate_total_loss(self, 
                           scenario: Dict) -> Dict:
        """
        Calcula la pérdida total de trayecto outdoor-to-indoor.
        
        Args:
            scenario: Diccionario con:
                - 'distance_m': distancia horizontal en m
                - 'frequency_mhz': frecuencia en MHz
                - 'tx_height_m': altura antena TX
                - 'rx_height_m': altura receptor
                - 'environment': 'urban', 'suburban', 'open'
                - 'facade_material': tipo de fachada
                - 'facade_loss_angle': ángulo de incidencia
                - 'num_internal_walls': número de paredes interiores
                - 'wall_type': tipo de pared interior
                - 'num_floors': número de forjados arriba
                - 'floor_type': tipo de forjado
                
        Returns:
            Diccionario con detalles de pérdidas
        """
        
        results = {
            'frequency_mhz': scenario['frequency_mhz'],
            'distance_m': scenario['distance_m'],
        }
        
        # Pérdida outdoor
        outdoor_loss = self.outdoor_model.cost231_hata(
            scenario['distance_m'],
            scenario['frequency_mhz'],
            scenario.get('tx_height_m', 25),
            scenario.get('rx_height_m', 1.5),
            scenario.get('environment', 'urban')
        )
        results['outdoor_loss_db'] = outdoor_loss
        
        # Pérdida fachada
        facade_loss = self.indoor_model.facade_loss(
            scenario['frequency_mhz'],
            scenario.get('facade_material', 'concrete_wall'),
            scenario.get('facade_loss_angle', 0)
        )
        results['facade_loss_db'] = facade_loss
        
        # Pérdida paredes interiores
        wall_loss = self.indoor_model.internal_walls_loss(
            scenario.get('num_internal_walls', 0),
            scenario.get('wall_type', 'brick_wall'),
            scenario['frequency_mhz']
        )
        results['wall_loss_db'] = wall_loss
        
        # Pérdida forjados
        floor_loss = self.indoor_model.floor_ceiling_loss(
            scenario.get('num_floors', 0),
            scenario.get('floor_type', 'concrete'),
            scenario['frequency_mhz']
        )
        results['floor_loss_db'] = floor_loss
        
        # Total
        total_loss = outdoor_loss + facade_loss + wall_loss + floor_loss
        results['total_loss_db'] = total_loss
        
        return results
