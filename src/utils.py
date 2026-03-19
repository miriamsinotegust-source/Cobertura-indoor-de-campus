"""
Utilidades y funciones auxiliares.
Gestión de datos, visualización y reportes.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from typing import Dict, List, Tuple
import json
import csv


class ReportGenerator:
    """Genera reportes de cobertura."""
    
    @staticmethod
    def generate_summary_table(measurements: List[Dict]) -> pd.DataFrame:
        """
        Genera tabla de resumen de medidas.
        
        Args:
            measurements: Lista de puntos medidos
            
        Returns:
            DataFrame con resumen
        """
        data = []
        for i, m in enumerate(measurements):
            data.append({
                'ID': i,
                'Ubicación': m.get('location', ''),
                'Planta': m.get('floor', ''),
                'Potencia (dBm)': m.get('power_dbm', None),
                'Tipo': m.get('type', ''),
                'Notas': m.get('notes', ''),
            })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_loss_report(scenarios: List[Dict]) -> pd.DataFrame:
        """
        Genera tabla con análisis de pérdidas.
        
        Args:
            scenarios: Lista de escenarios con análisis
            
        Returns:
            DataFrame con pérdidas desglosadas
        """
        data = []
        for scenario in scenarios:
            data.append({
                'Ubicación': scenario.get('location', ''),
                'Distancia (m)': scenario.get('distance_m', ''),
                'Frecuencia (MHz)': scenario.get('frequency_mhz', ''),
                'Pérdida Outdoor (dB)': scenario.get('outdoor_loss_db', ''),
                'Pérdida Fachada (dB)': scenario.get('facade_loss_db', ''),
                'Pérdida Paredes (dB)': scenario.get('wall_loss_db', ''),
                'Pérdida Forjados (dB)': scenario.get('floor_loss_db', ''),
                'Pérdida Total (dB)': scenario.get('total_loss_db', ''),
                'Potencia RX (dBm)': scenario.get('rxpower_dbm', ''),
                'Umbral (dBm)': scenario.get('threshold_dbm', ''),
                'Margen (dB)': scenario.get('margin_db', ''),
                'Cobertura': scenario.get('status', ''),
            })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def save_report_csv(data: pd.DataFrame, filename: str) -> None:
        """Guarda reporte en CSV."""
        data.to_csv(filename, index=False, encoding='utf-8')
    
    @staticmethod
    def save_report_excel(data: pd.DataFrame, filename: str) -> None:
        """Guarda reporte en Excel."""
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            data.to_excel(writer, sheet_name='Análisis', index=False)
    
    @staticmethod
    def print_text_report(scenarios: List[Dict]) -> str:
        """
        Genera reporte en texto plano.
        
        Args:
            scenarios: Lista de escenarios analizados
            
        Returns:
            String con reporte formateado
        """
        report = []
        report.append("=" * 80)
        report.append("ANÁLISIS DE COBERTURA INDOOR - CAMPUS/HOSPITAL")
        report.append("=" * 80)
        report.append("")
        
        for i, scenario in enumerate(scenarios, 1):
            report.append(f"PUNTO {i}: {scenario.get('location', '')}")
            report.append("-" * 80)
            report.append(f"  Descripción: {scenario.get('description', '')}")
            report.append(f"  Planta: {scenario.get('floor', '')}")
            report.append(f"  Tipo: {scenario.get('type', '')}")
            report.append("")
            
            report.append("ANÁLISIS DE PÉRDIDAS:")
            report.append(f"  Distancia antena: {scenario.get('distance_m', '')} m")
            report.append(f"  Frecuencia: {scenario.get('frequency_mhz', '')} MHz")
            report.append(f"  Altura antena TX: {scenario.get('tx_height_m', '')} m")
            report.append("")
            
            report.append(f"  Pérdida outdoor (COST231): {scenario.get('outdoor_loss_db', ''):.1f} dB")
            report.append(f"  Pérdida fachada: {scenario.get('facade_loss_db', ''):.1f} dB")
            report.append(f"  Pérdida paredes interiores: {scenario.get('wall_loss_db', ''):.1f} dB")
            report.append(f"  Pérdida forjados/techos: {scenario.get('floor_loss_db', ''):.1f} dB")
            report.append(f"  {'─' * 40}")
            report.append(f"  PÉRDIDA TOTAL: {scenario.get('total_loss_db', ''):.1f} dB")
            report.append("")
            
            report.append("ANÁLISIS DE POTENCIA:")
            report.append(f"  Potencia RX: {scenario.get('rxpower_dbm', ''):.1f} dBm")
            report.append(f"  Umbral servicio: {scenario.get('threshold_dbm', '')} dBm")
            report.append(f"  Margen: {scenario.get('margin_db', ''):.1f} dB")
            report.append(f"  Estado: {scenario.get('status', '')}")
            
            if scenario.get('shortfall_db', 0) > 0:
                report.append(f"  ⚠️  Déficit: -{scenario.get('shortfall_db', ''):.1f} dB")
            report.append("")
            report.append("")
        
        return "\n".join(report)


class Visualizer:
    """Visualización de datos de cobertura."""
    
    @staticmethod
    def plot_coverage_map(coverage_map: Dict, title: str = 'Mapa de Cobertura') -> None:
        """
        Grafica mapa de cobertura con contornos.
        
        Args:
            coverage_map: Salida de create_coverage_map
            title: Título de la gráfica
        """
        plt.figure(figsize=(12, 8))
        
        X = coverage_map['X']
        Y = coverage_map['Y']
        Z = coverage_map['Z']
        
        # Colormap personalizado: rojo (malo) a verde (bueno)
        levels = [-120, -110, -100, -90, -80, -70]
        contourf = plt.contourf(X, Y, Z, levels=levels, cmap='RdYlGn')
        plt.colorbar(contourf, label='Potencia (dBm)')
        
        # Puntos de medida
        points = coverage_map['original_points']
        values = coverage_map['original_values']
        scatter = plt.scatter(points[:, 0], points[:, 1], 
                            c=values, marker='o', s=100,
                            edgecolors='black', linewidth=2, cmap='RdYlGn')
        
        plt.xlabel('X (m)')
        plt.ylabel('Y (m)')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.axis('equal')
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def plot_loss_comparison(scenarios: List[Dict]) -> None:
        """
        Grafica comparación de pérdidas entre puntos.
        
        Args:
            scenarios: Lista de escenarios
        """
        locations = [s.get('location', f"Punto {i}") for i, s in enumerate(scenarios)]
        
        outdoor = [s.get('outdoor_loss_db', 0) for s in scenarios]
        facade = [s.get('facade_loss_db', 0) for s in scenarios]
        walls = [s.get('wall_loss_db', 0) for s in scenarios]
        floors = [s.get('floor_loss_db', 0) for s in scenarios]
        
        x = np.arange(len(locations))
        width = 0.2
        
        plt.figure(figsize=(12, 6))
        plt.bar(x - 1.5*width, outdoor, width, label='Outdoor', color='blue')
        plt.bar(x - 0.5*width, facade, width, label='Fachada', color='orange')
        plt.bar(x + 0.5*width, walls, width, label='Paredes', color='red')
        plt.bar(x + 1.5*width, floors, width, label='Forjados', color='purple')
        
        plt.xlabel('Ubicación')
        plt.ylabel('Pérdida (dB)')
        plt.title('Comparación de Pérdidas por Punto')
        plt.xticks(x, locations, rotation=45, ha='right')
        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def plot_coverage_status(scenarios: List[Dict]) -> None:
        """
        Grafica estado de cobertura (pasada/fallida).
        
        Args:
            scenarios: Lista de escenarios
        """
        locations = [s.get('location', f"Punto {i}") for i, s in enumerate(scenarios)]
        margins = [s.get('margin_db', 0) for s in enumerate(scenarios)]
        colors = ['green' if m >= 0 else 'red' for m in margins]
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(locations, margins, color=colors, edgecolor='black')
        
        # Línea de referencia en 0
        plt.axhline(y=0, color='black', linestyle='--', linewidth=1)
        
        plt.xlabel('Ubicación')
        plt.ylabel('Margen (dB)')
        plt.title('Estado de Cobertura por Punto')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def plot_frequency_comparison(frequencies_mhz: List[float],
                                scenarios: List[Dict]) -> None:
        """
        Compara cobertura en diferentes frecuencias.
        
        Args:
            frequencies_mhz: Lista de frecuencias en MHz
            scenarios: Escenarios en cada frecuencia
        """
        plt.figure(figsize=(10, 6))
        
        for scenario in scenarios:
            plt.plot(frequencies_mhz, [s.get('total_loss_db', 0) 
                                      for s in scenario.get('by_frequency', [])],
                    marker='o', label=scenario.get('location', ''))
        
        plt.xlabel('Frecuencia (MHz)')
        plt.ylabel('Pérdida Total (dB)')
        plt.title('Pérdida vs Frecuencia')
        plt.xscale('log')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()


class DataExporter:
    """Exporta datos en varios formatos."""
    
    @staticmethod
    def export_scenarios_json(scenarios: List[Dict], filename: str) -> None:
        """Exporta escenarios a JSON."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(scenarios, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def export_scenarios_csv(scenarios: List[Dict], filename: str) -> None:
        """Exporta escenarios a CSV."""
        if not scenarios:
            return
        
        keys = scenarios[0].keys()
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(scenarios)
    
    @staticmethod
    def import_scenarios_json(filename: str) -> List[Dict]:
        """Importa escenarios desde JSON."""
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def import_scenarios_csv(filename: str) -> List[Dict]:
        """Importa escenarios desde CSV."""
        scenarios = []
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convertir valores numéricos
                for key in row:
                    try:
                        row[key] = float(row[key])
                    except (ValueError, TypeError):
                        pass
                scenarios.append(row)
        return scenarios


class BuildingModel:
    """Modelo del edificio para la práctica."""
    
    @staticmethod
    def create_sample_campus() -> Dict:
        """
        Crea modelo del campus de ejemplo.
        
        Returns:
            Diccionario con información del edificio
        """
        building = {
            'name': 'Campus/Hospital - Edificio de Ejemplo',
            'floors': [
                {
                    'name': 'Semisótano técnico',
                    'z_min': -5,
                    'z_max': 0,
                    'height_m': 3,
                    'description': 'Instalaciones técnicas, servidores'
                },
                {
                    'name': 'Planta Baja',
                    'z_min': 0,
                    'z_max': 3.5,
                    'height_m': 3.5,
                    'description': 'Entrada, recepción, aulas'
                },
                {
                    'name': 'Primera Planta',
                    'z_min': 3.5,
                    'z_max': 7,
                    'height_m': 3.5,
                    'description': 'Aulas, laboratorios'
                },
                {
                    'name': 'Segunda Planta',
                    'z_min': 7,
                    'z_max': 10.5,
                    'height_m': 3.5,
                    'description': 'Aulas, despachos'
                },
            ],
            'zones': [
                {
                    'name': 'Entrada principal',
                    'bounds': (0, 10, 0, 5),
                    'description': 'Acceso principal del edificio'
                },
                {
                    'name': 'Aula 2ª Planta',
                    'bounds': (30, 50, 30, 45),
                    'description': 'Sala de aulas segunda planta'
                },
                {
                    'name': 'Archivo/Semisótano',
                    'bounds': (40, 55, 5, 20),
                    'description': 'Archivo en semisótano técnico'
                },
            ],
            'dimensions': {
                'x_m': 60,
                'y_m': 50,
                'z_m': 10.5,
            },
            'external_antenna': {
                'x': 30,
                'y': 25,
                'z': 25,  # 20-25 m según enunciado
                'type': 'omnidirectional',
                'gain_dbi': 2,
            }
        }
        
        return building
