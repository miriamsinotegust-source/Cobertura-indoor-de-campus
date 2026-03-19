"""
Paquete de análisis de cobertura indoor para campus/hospitales.
"""

__version__ = "2.0"
__author__ = "Sistema de análisis de cobertura"

# Importar módulos principales
from src.propagation import PathLossCalculator, OutdoorPropagation, IndoorPenetration
from src.thresholds import ServiceThresholds, PowerBudget
from src.solutions import SolutionRecommendation, CoveragePlanning
from src.materials import FACADE_MATERIALS, INTERNAL_WALLS, FLOORS_CEILINGS
from src.utils import ReportGenerator, Visualizer, DataExporter, BuildingModel
from src.interpolation import CoverageInterpolation, SpatialAnalysis, GeoJSONExporter

__all__ = [
    'PathLossCalculator',
    'OutdoorPropagation',
    'IndoorPenetration',
    'ServiceThresholds',
    'PowerBudget',
    'SolutionRecommendation',
    'CoveragePlanning',
    'FACADE_MATERIALS',
    'INTERNAL_WALLS',
    'FLOORS_CEILINGS',
    'ReportGenerator',
    'Visualizer',
    'DataExporter',
    'BuildingModel',
    'CoverageInterpolation',
    'SpatialAnalysis',
    'GeoJSONExporter',
]
