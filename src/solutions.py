"""
Evaluación y propuesta de soluciones de cobertura indoor.
Incluye análisis de DAS, repetidores y small cells.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class CoverageSolution:
    """Solución de cobertura propuesta."""
    name: str
    type: str  # 'DAS', 'repeater', 'femtocell', 'macro_opt'
    cost_index: float  # Coste relativo (1.0 = base)
    coverage_gain_db: float  # Ganancia en dB respecto a situación actual
    implementation_time_days: int
    coverage_area_sqm: float
    upfront_cost: float  # €
    annual_opex: float  # €/año
    pros: List[str]
    cons: List[str]
    requirements: Dict


class SolutionRecommendation:
    """Sistema de recomendación de soluciones según análisis de cobertura."""
    
    # Soluciones predefinidas
    SOLUTIONS = {
        'DAS_distributed': CoverageSolution(
            name='DAS Distribuida',
            type='DAS',
            cost_index=8.0,
            coverage_gain_db=15,
            implementation_time_days=60,
            coverage_area_sqm=5000,
            upfront_cost=80000,
            annual_opex=8000,
            pros=[
                'Cobertura uniforme en toda la zona',
                'Buena calidad de voz y datos',
                'Flexible: se pueden añadir antenas',
                'Bajo consumo de energía',
                'Permite múltiples operadores'
            ],
            cons=[
                'Coste de instalación muy alto',
                'Requiere cableado extenso',
                'Tiempo de instalación largo',
                'Requiere planificación detallada',
                'Mantenimiento complejo'
            ],
            requirements={
                'space_for_cable_routing': True,
                'central_processing_unit': True,
                'network_connection': True,
                'power_supply': True,
            }
        ),
        'repeater_gsm': CoverageSolution(
            name='Repetidor GSM/UMTS',
            type='repeater',
            cost_index=2.0,
            coverage_gain_db=8,
            implementation_time_days=5,
            coverage_area_sqm=500,
            upfront_cost=3000,
            annual_opex=500,
            pros=[
                'Instalación rápida',
                'Bajo coste inicial',
                'Bueno para áreas pequeñas',
                'Bajo consumo',
                'Portátil'
            ],
            cons=[
                'Limitado a voz y SMS',
                'Riesgo de retroalimentación',
                'Limitado a banda estrecha',
                'Requiere sintonización',
                'Puede causar interferencias'
            ],
            requirements={
                'gsm_signal': True,
                'clear_line_of_sight': False,
                'network_connection': False,
                'power_supply': True,
            }
        ),
        'small_cell_lte': CoverageSolution(
            name='Small Cell LTE',
            type='small_cell',
            cost_index=3.5,
            coverage_gain_db=12,
            implementation_time_days=10,
            coverage_area_sqm=1000,
            upfront_cost=8000,
            annual_opex=2000,
            pros=[
                'Buena cobertura LTE/4G',
                'Instalación moderada',
                'Buena para datos',
                'Bajo consumo comparado con macro',
                'Flexible'
            ],
            cons=[
                'Requiere conexión backhaul',
                'Coste de backhaul puede ser alto',
                'Requiere tarjeta SIM operador',
                'Complejidad operativa',
                'Limitado a un operador'
            ],
            requirements={
                'backhaul_connection': True,
                'gps_location': False,
                'operator_agreement': True,
                'power_supply': True,
            }
        ),
        'femtocell': CoverageSolution(
            name='Femtocell (3G/4G)',
            type='femtocell',
            cost_index=1.5,
            coverage_gain_db=10,
            implementation_time_days=2,
            coverage_area_sqm=300,
            upfront_cost=1500,
            annual_opex=300,
            pros=[
                'Muy bajo coste',
                'Instalación trivial',
                'Acceso a datos 3G/4G',
                'Bajo consumo',
                'Portátil'
            ],
            cons=[
                'Cobertura limitada',
                'Requiere conexión ADSL/fibra',
                'Un solo operador',
                'Limitaciones de usuarios simultáneos',
                'Puede afectar macrocelda'
            ],
            requirements={
                'adsl_or_fiber': True,
                'gps_location': True,
                'operator_agreement': True,
                'power_supply': True,
            }
        ),
        'optimization_macro': CoverageSolution(
            name='Optimización Macro',
            type='macro_opt',
            cost_index=0.5,
            coverage_gain_db=6,
            implementation_time_days=15,
            coverage_area_sqm=10000,
            upfront_cost=5000,
            annual_opex=1000,
            pros=[
                'Fácil de implementar',
                'Bajo coste',
                'Mejora operador existente',
                'Cubre área grande',
                'Sin infraestructura nueva'
            ],
            cons=[
                'Limitado en ganancia',
                'Requiere acceso a antenas macro',
                'Impacto limitado indoor',
                'Puede afectar a otras áreas',
                'Tiempo de aprobación'
            ],
            requirements={
                'operator_site_access': True,
                'rf_survey': True,
                'network_traffic_analysis': True,
                'power_supply': False,
            }
        ),
    }
    
    @staticmethod
    def recommend(shortfall_db: float, area_sqm: float,
                 budget_euros: float, timeline_days: int,
                 has_operator_agreement: bool = False,
                 has_backhaul: bool = False) -> List[Tuple[str, CoverageSolution, Dict]]:
        """
        Recomienda soluciones según el análisis de cobertura.
        
        Args:
            shortfall_db: Déficit de cobertura en dB (< 0 = insuficiente)
            area_sqm: Área a cubrir en m²
            budget_euros: Presupuesto disponible
            timeline_days: Plazo para implementación
            has_operator_agreement: Si hay acuerdo con operador
            has_backhaul: Si hay conexión de backhaul disponible
            
        Returns:
            Lista de tuplas (ranking, nombre_solución, score_dict)
        """
        recommendations = []
        
        # Puntuación de cada solución
        for solution_name, solution in SolutionRecommendation.SOLUTIONS.items():
            score = 0
            details = {}
            
            # Evaluación técnica
            coverage_adequacy = solution.coverage_gain_db / abs(shortfall_db + 1)
            score += coverage_adequacy * 30
            details['coverage'] = coverage_adequacy
            
            # Evaluación de coste
            if solution.upfront_cost <= budget_euros:
                score += 20
                details['cost_ok'] = True
            else:
                budget_ratio = budget_euros / solution.upfront_cost
                score += budget_ratio * 20
                details['cost_ok'] = False
            
            # Evaluación de tiempo
            if solution.implementation_time_days <= timeline_days:
                score += 15
                details['time_ok'] = True
            else:
                score += 5
                details['time_ok'] = False
            
            # Evaluación de cobertura de área
            if solution.coverage_area_sqm >= area_sqm * 0.8:
                score += 20
                details['area_ok'] = True
            else:
                area_ratio = solution.coverage_area_sqm / area_sqm
                score += area_ratio * 20
                details['area_ok'] = False
            
            # Requisitos especiales
            if has_backhaul and solution.requirements.get('backhaul_connection'):
                score += 10
            if has_operator_agreement and solution.requirements.get('operator_agreement'):
                score += 10
            
            details['score'] = score
            recommendations.append((solution_name, solution, details))
        
        # Ordenar por puntuación
        recommendations.sort(key=lambda x: x[2]['score'], reverse=True)
        
        return recommendations


class CoveragePlanning:
    """Herramientas de planificación de cobertura."""
    
    @staticmethod
    def calculate_das_nodes(area_sqm: float, node_spacing_m: float = 30) -> int:
        """
        Calcula número de nodos DAS necesarios.
        
        Args:
            area_sqm: Área a cubrir en m²
            node_spacing_m: Separación entre nodos en m
            
        Returns:
            Número de nodos
        """
        # Asumiendo distribución aproximadamente cuadrada
        side_m = np.sqrt(area_sqm)
        nodes_per_side = int(np.ceil(side_m / node_spacing_m))
        total_nodes = nodes_per_side ** 2
        return total_nodes
    
    @staticmethod
    def estimate_cost(solution_type: str, area_sqm: float,
                     num_elements: int = 1) -> Dict:
        """
        Estima coste de implementación.
        
        Args:
            solution_type: 'DAS', 'repeater', 'small_cell', 'femtocell'
            area_sqm: Área a cubrir
            num_elements: Número de elementos (nodos, antenas, etc.)
            
        Returns:
            Diccionario con desglose de costes
        """
        costs = {
            'DAS': {
                'unit_cost': 2000,  # € por nodo
                'installation': 500,  # € por nodo
                'cable_and_infrastructure': 3000,  # €
            },
            'repeater': {
                'unit_cost': 1000,  # €
                'installation': 200,  # €
                'cable_and_infrastructure': 0,  # €
            },
            'small_cell': {
                'unit_cost': 4000,  # €
                'installation': 500,  # €
                'cable_and_infrastructure': 1000,  # € backhaul
            },
            'femtocell': {
                'unit_cost': 300,  # €
                'installation': 100,  # €
                'cable_and_infrastructure': 0,  # €
            },
        }
        
        base_costs = costs.get(solution_type, {})
        
        total = (base_costs.get('unit_cost', 0) * num_elements +
                base_costs.get('installation', 0) * num_elements +
                base_costs.get('cable_and_infrastructure', 0))
        
        return {
            'equipment': base_costs.get('unit_cost', 0) * num_elements,
            'installation': base_costs.get('installation', 0) * num_elements,
            'infrastructure': base_costs.get('cable_and_infrastructure', 0),
            'total_upfront': total,
            'annual_opex': total * 0.15,  # Asumiendo 15% de OPEX anual
        }


# Importar numpy para cálculos
import numpy as np
