"""
PRÁCTICA 2: COBERTURA INDOOR DE CAMPUS/HOSPITAL
Ejemplo completo de análisis de cobertura indoor

Objetivo: Analizar la cobertura de una portadora macro en tres puntos
de un edificio real y proponer mejoras si es necesario.
"""

import sys
sys.path.insert(0, '/workspaces/Cobertura-indoor-de-campus/src')

from propagation import PathLossCalculator
from thresholds import ServiceThresholds, PowerBudget
from solutions import SolutionRecommendation
from utils import ReportGenerator, Visualizer, DataExporter, BuildingModel
import numpy as np


def define_measurement_points():
    """
    Define los tres puntos de medida según el enunciado.
    
    Returns:
        Lista de diccionarios con información de cada punto
    """
    points = [
        {
            'id': 1,
            'location': 'Entrada del edificio',
            'floor': 'Planta Baja',
            'description': 'Acceso principal, recepción',
            'x': 5,
            'y': 2.5,
            'z': 1.7,  # A altura de persona
            'type': 'Voice+Data',
            # Pérdidas esperadas
            'distance_m': 35,  # Distancia a antena externa estimada
            'frequency_mhz': 1800,  # LTE 1800 MHz
            'tx_height_m': 25,
            'rx_height_m': 1.7,
            'environment': 'urban',
            'facade_material': 'concrete_wall',
            'facade_loss_angle': 0,
            'num_internal_walls': 0,
            'wall_type': 'brick_wall',
            'num_floors': 0,
            'floor_type': 'concrete',
        },
        {
            'id': 2,
            'location': 'Aula de segunda planta',
            'floor': 'Segunda Planta',
            'description': 'Sala de aulas, centro del edificio',
            'x': 40,
            'y': 37.5,
            'z': 8.5,
            'type': 'Voice+Data',
            'distance_m': 50,  # Distancia más lejana
            'frequency_mhz': 1800,
            'tx_height_m': 25,
            'rx_height_m': 1.7,
            'environment': 'urban',
            'facade_material': 'concrete_wall',
            'facade_loss_angle': 45,  # Ángulo de incidencia peor
            'num_internal_walls': 2,  # Dos paredes interiores
            'wall_type': 'concrete',
            'num_floors': 2,  # Dos forjados (planta baja y primera)
            'floor_type': 'concrete',
        },
        {
            'id': 3,
            'location': 'Semisótano/Archivo',
            'floor': 'Semisótano',
            'description': 'Almacén de documentos, zona técnica',
            'x': 47.5,
            'y': 12.5,
            'z': -2.5,
            'type': 'Data',
            'distance_m': 55,
            'frequency_mhz': 1800,
            'tx_height_m': 25,
            'rx_height_m': -2.5,
            'environment': 'urban',
            'facade_material': 'reinforced_concrete',
            'facade_loss_angle': 60,  # Ángulo muy oblicuo
            'num_internal_walls': 1,
            'wall_type': 'concrete',
            'num_floors': 1,  # Un forjado (nivel planta baja)
            'floor_type': 'concrete',
        },
    ]
    
    return points


def analyze_point(point: dict, calculator: PathLossCalculator) -> dict:
    """
    Analiza un punto de medida.
    
    Args:
        point: Diccionario con información del punto
        calculator: Instancia de PathLossCalculator
        
    Returns:
        Diccionario con análisis completo
    """
    # Calcular pérdidas
    loss_results = calculator.calculate_total_loss(point)
    
    # Calcular potencia recibida
    # Valores tipicos para macro celda LTE
    tx_power_dbm = 43  # 20W típico
    tx_gain_dbi = 2  # Antena omnidireccional
    rx_gain_dbi = 0  # Smartphone referencia isotrópica
    
    rxpower_dbm = PowerBudget.calculate_rxpower(
        tx_power_dbm, tx_gain_dbi, rx_gain_dbi,
        loss_results['total_loss_db']
    )
    
    # Evaluar umbral según servicio
    technology = 'LTE'
    service = 'voice' if 'voice' in point.get('type', '').lower() else 'browsing'
    
    threshold_result = ServiceThresholds.check_coverage(
        rxpower_dbm, technology, service,
        environment='indoor_non_los'
    )
    
    # Compilar resultado
    result = {
        **point,
        **loss_results,
        'tx_power_dbm': tx_power_dbm,
        'tx_gain_dbi': tx_gain_dbi,
        'rx_gain_dbi': rx_gain_dbi,
        'rxpower_dbm': rxpower_dbm,
        'technology': technology,
        'service': service,
        **threshold_result,
    }
    
    return result


def print_point_analysis(result: dict) -> None:
    """
    Imprime análisis de un punto de forma legible.
    
    Args:
        result: Diccionario con análisis del punto
    """
    print("\n" + "="*70)
    print(f"PUNTO {result['id']}: {result['location']}")
    print("="*70)
    print(f"Ubicación: {result['description']}")
    print(f"Planta: {result['floor']}")
    print(f"Tipo de servicio: {result['type']}")
    print()
    
    print("ESCENARIO PROPAGACIÓN:")
    print(f"  • Distancia a antena: {result['distance_m']} m")
    print(f"  • Frecuencia: {result['frequency_mhz']} MHz (LTE {result['frequency_mhz']})")
    print(f"  • Altura antena TX: {result['tx_height_m']} m")
    print(f"  • Altura receptor: {result['rx_height_m']} m")
    print()
    
    print("DESGLOSE DE PÉRDIDAS:")
    print(f"  • Pérdida outdoor (COST231-Hata): {result['outdoor_loss_db']:.1f} dB")
    print(f"  • Pérdida fachada ({result['facade_material']}): {result['facade_loss_db']:.1f} dB")
    
    if result['num_internal_walls'] > 0:
        print(f"  • Pérdida paredes interiores ({result['num_internal_walls']}x {result['wall_type']}): {result['wall_loss_db']:.1f} dB")
    else:
        print(f"  • Pérdida paredes interiores: 0 dB (acceso directo)")
    
    if result['num_floors'] > 0:
        print(f"  • Pérdida forjados ({result['num_floors']}x {result['floor_type']}): {result['floor_loss_db']:.1f} dB")
    else:
        print(f"  • Pérdida forjados: 0 dB (mismo nivel)")
    
    print(f"  {'─'*65}")
    print(f"  PÉRDIDA TOTAL DE TRAYECTO: {result['total_loss_db']:.1f} dB")
    print()
    
    print("PRESUPUESTO DE ENLACE:")
    print(f"  • Potencia transmitida: {result['tx_power_dbm']} dBm (20W)")
    print(f"  • Ganancia antena TX: {result['tx_gain_dbi']} dBi")
    print(f"  • Ganancia antena RX: {result['rx_gain_dbi']} dBi")
    print(f"  • Pérdida trayecto: {result['total_loss_db']:.1f} dB")
    print(f"  {'─'*65}")
    print(f"  Potencia recibida: {result['rxpower_dbm']:.1f} dBm")
    print()
    
    print("EVALUACIÓN DE COBERTURA:")
    print(f"  • Tecnología: {result['technology']}")
    print(f"  • Servicio requerido: {result['service']}")
    print(f"  • Umbral sensibilidad RX: {result['sensitivity_dbm']} dBm")
    print(f"  • Margen de desvanecimiento: {result['fade_margin_db']} dB")
    print(f"  • Umbral con margen: {result['threshold_with_margin_dbm']} dBm")
    print(f"  {'─'*65}")
    print(f"  Margen disponible: {result['margin_db']:.1f} dB")
    print(f"  Estado: {'✓ COBERTURA OK' if result['has_coverage'] else '✗ NO HAY COBERTURA'}")
    
    if not result['has_coverage']:
        print(f"  ⚠️  Déficit: {result['shortfall_db']:.1f} dB")
    print()


def compare_frequencies(point: dict, calculator: PathLossCalculator,
                       frequencies_mhz: list) -> dict:
    """
    Compara mismo punto en diferentes frecuencias.
    
    Args:
        point: Punto a analizar
        calculator: PathLossCalculator
        frequencies_mhz: Lista de frecuencias
        
    Returns:
        Análisis comparativo
    """
    print(f"\nCOMPARACIÓN DE FRECUENCIAS - {point['location']}")
    print("┌─────────────────────────────────────────────────────┬──────────────────┐")
    print("│ Frecuencia │ Pérd.Total │ Potencia RX │ Cobertura   │ Estado           │")
    print("├─────────────────────────────────────────────────────┼──────────────────┤")
    
    results = {}
    
    for freq_mhz in frequencies_mhz:
        # Copiar punto y cambiar frecuencia
        scenario = point.copy()
        scenario['frequency_mhz'] = freq_mhz
        
        # Calcular
        loss_results = calculator.calculate_total_loss(scenario)
        
        tx_power_dbm = 43
        tx_gain_dbi = 2
        rx_gain_dbi = 0
        
        rxpower = PowerBudget.calculate_rxpower(
            tx_power_dbm, tx_gain_dbi, rx_gain_dbi,
            loss_results['total_loss_db']
        )
        
        service = 'voice' if 'voice' in point.get('type', '').lower() else 'browsing'
        threshold = ServiceThresholds.get_threshold('LTE', service)
        margin = rxpower - threshold
        has_coverage = margin >= -10  # Con algún margen
        
        status = "✓ OK" if has_coverage else "✗ INSUFICIENTE"
        
        print(f"│ {freq_mhz:5.0f} MHz │ {loss_results['total_loss_db']:7.1f} dB │ {rxpower:7.1f} dBm │ {margin:5.1f} dB │ {status:16} │")
        
        results[freq_mhz] = {
            'total_loss_db': loss_results['total_loss_db'],
            'rxpower_dbm': rxpower,
            'margin_db': margin,
            'has_coverage': has_coverage,
        }
    
    print("└─────────────────────────────────────────────────────┴──────────────────┘")
    
    return results


def main():
    """Ejecuta el análisis completo de la práctica."""
    
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "PRÁCTICA 2: COBERTURA INDOOR DE CAMPUS" + " "*15 + "║")
    print("║" + " "*18 + "Edificio de Varias Plantas + Semisótano" + " "*10 + "║")
    print("╚" + "="*68 + "╝")
    
    # 1. Crear calculadora
    calculator = PathLossCalculator()
    
    # 2. Definir puntos de medida
    points = define_measurement_points()
    print("\n📍 Se analizarán 3 puntos de medida según el enunciado:")
    for p in points:
        print(f"   • {p['location']} (Planta: {p['floor']})")
    
    # 3. Analizar cada punto
    all_results = []
    
    print("\n" + "="*70)
    print("ANÁLISIS DETALLADO DE COBERTURA")
    print("="*70)
    
    for point in points:
        result = analyze_point(point, calculator)
        all_results.append(result)
        print_point_analysis(result)
    
    # 4. Resumen en tabla
    print("\n" + "="*70)
    print("RESUMEN DE PUNTOS DE MEDIDA")
    print("="*70)
    
    report_gen = ReportGenerator()
    loss_data = report_gen.generate_loss_report(all_results)
    print(loss_data.to_string())
    
    # Guardar reporte
    report_gen.save_report_csv(loss_data, '/workspaces/Cobertura-indoor-de-campus/results/analisis_cobertura.csv')
    print("\n✓ Reporte guardado en 'results/analisis_cobertura.csv'")
    
    # 5. Comparación de frecuencias
    print("\n" + "="*70)
    print("EXTENSIÓN OPCIONAL: ANÁLISIS DE FRECUENCIAS")
    print("="*70)
    
    frequencies = [700, 800, 1800, 2100, 2600]
    freq_results = {}
    for point in points:
        freq_results[point['location']] = compare_frequencies(point, calculator, frequencies)
    
    # 6. Propuesta de mejoras para puntos críticos
    print("\n" + "="*70)
    print("PROPUESTA DE SOLUCIONES")
    print("="*70)
    
    for result in all_results:
        if not result['has_coverage']:
            print(f"\n⚠️  {result['location']}: COBERTURA INSUFICIENTE")
            print(f"   Déficit: {result['shortfall_db']:.1f} dB")
            
            # Recomendar soluciones
            recommendations = SolutionRecommendation.recommend(
                shortfall_db=-result['shortfall_db'],
                area_sqm=1000,  # Área aproximada del aula
                budget_euros=10000,
                timeline_days=30,
                has_operator_agreement=False,
                has_backhaul=False
            )
            
            print("\n   Soluciones recomendadas:")
            for i, (sol_name, solution, details) in enumerate(recommendations[:3], 1):
                print(f"\n   {i}. {solution.name}")
                print(f"      • Coste: €{solution.upfront_cost:,.0f} (OPEX: €{solution.annual_opex:,}/año)")
                print(f"      • Ganancia cobertura: +{solution.coverage_gain_db} dB")
                print(f"      • Tiempo implementación: {solution.implementation_time_days} días")
                print(f"      • Score: {details['score']:.1f}/100")
    
    # 7. Recomendación final
    print("\n" + "="*70)
    print("RECOMENDACIÓN FINAL")
    print("="*70)
    
    coverage_analysis = {
        'total_points': len(all_results),
        'points_with_coverage': sum(1 for r in all_results if r['has_coverage']),
        'points_without_coverage': sum(1 for r in all_results if not r['has_coverage']),
    }
    
    coverage_percentage = (coverage_analysis['points_with_coverage'] / 
                         coverage_analysis['total_points'] * 100)
    
    print(f"\n📊 Resumen de cobertura:")
    print(f"   • Puntos analizados: {coverage_analysis['total_points']}")
    print(f"   • Con cobertura: {coverage_analysis['points_with_coverage']}")
    print(f"   • Sin cobertura: {coverage_analysis['points_without_coverage']}")
    print(f"   • Porcentaje: {coverage_percentage:.0f}%")
    
    if coverage_analysis['points_without_coverage'] == 0:
        print("\n✓ CONCLUSIÓN: Cobertura macro suficiente en todos los puntos.")
        print("  No se requiere infraestructura indoor adicional.")
    else:
        print("\n✗ CONCLUSIÓN: Se requiere refuerzo indoor en:")
        for result in all_results:
            if not result['has_coverage']:
                print(f"  • {result['location']}: déficit de {result['shortfall_db']:.1f} dB")
        
        print("\n  Soluciones recomendadas (por orden de preferencia):")
        print("  1. DAS distribuida: Cobertura uniforme, pero coste elevado")
        print("  2. Small Cell LTE: Buen compromiso coste-cobertura")
        print("  3. Repetidor: Bajo coste pero limitado a banda estrecha")
    
    # Guardar resultados completos en JSON
    data_exporter = DataExporter()
    data_exporter.export_scenarios_json(all_results, 
                                       '/workspaces/Cobertura-indoor-de-campus/results/resultados_completos.json')
    print("\n✓ Resultados completos guardados en 'results/resultados_completos.json'")
    
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    main()
