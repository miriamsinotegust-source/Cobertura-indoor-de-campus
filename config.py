# Archivo de configuración con constantes globales

# Frequencia de portadora principal
CARRIER_FREQUENCY_MHZ = 1800  # LTE 1800 MHz (Principal)
BACKUP_FREQUENCY_MHZ = 2100   # UMTS 2100 MHz (Respaldo)

# Parámetros de antena externa
EXTERNAL_ANTENNA_HEIGHT_M = 25  # Altura 20-25 m según normas
EXTERNAL_ANTENNA_GAIN_DBI = 2   # dBi (omnidireccional)

# Potencia transmitida (Macro celda típica)
TX_POWER_DBM = 43  # 20W en dBm

# Parámetros de receptor (Smartphone LTE típico)
RX_ANTENNA_GAIN_DBI = 0  # Referencia isotrópica
RX_SENSITIVITY_VOICE_DBM = -100  # Voz confiable
RX_SENSITIVITY_DATA_DBM = -85   # Datos básicos
NOISE_FIGURE_DB = 6  # dB (receptor moderno)

# Márgenes de desvanecimiento (multipath, shadowing)
FADE_MARGIN_OUTDOOR_DB = 3
FADE_MARGIN_INDOOR_LOS_DB = 8
FADE_MARGIN_INDOOR_NLOS_DB = 15  # Peor caso

# Pérdidas típicas por material (dB) - Rango
MATERIAL_LOSSES = {
    'facade_concrete': (12, 18),      # Hormigón armado
    'facade_brick': (8, 12),           # Ladrillo
    'interior_wall': (3, 5),           # Pared interior
    'floor_concrete': (12, 18),        # Forjado hormigón
    'floor_steel': (15, 20),           # Losa acero
}

# Bandas frecuencia para análisis comparativo
FREQUENCY_BANDS = {
    'lte_700': 700,
    'lte_800': 800,
    'lte_1800': 1800,
    'umts_2100': 2100,
    'lte_2600': 2600,
}

# Soluciones de cobertura disponibles
COVERAGE_SOLUTIONS = {
    'macro_optimization': {
        'cost_index': 0.5,
        'coverage_gain_db': (3, 5),
        'implementation_days': 15,
    },
    'repeater': {
        'cost_index': 2.0,
        'coverage_gain_db': (8, 12),
        'implementation_days': 5,
    },
    'small_cell': {
        'cost_index': 3.5,
        'coverage_gain_db': (12, 15),
        'implementation_days': 10,
    },
    'femtocell': {
        'cost_index': 1.5,
        'coverage_gain_db': (10, 12),
        'implementation_days': 2,
    },
    'das': {
        'cost_index': 8.0,
        'coverage_gain_db': (15, 20),
        'implementation_days': 60,
    },
}

# Edificio de ejemplo por defecto
DEFAULT_BUILDING = {
    'name': 'Campus/Hospital - Edificio Ejemplo',
    'dimensions': {
        'length_x': 60,
        'width_y': 50,
        'height_z': 10.5,
    },
    'floors': [
        {'name': 'Semisótano', 'z_range': (-5, 0)},
        {'name': 'Planta Baja', 'z_range': (0, 3.5)},
        {'name': '1ª Planta', 'z_range': (3.5, 7)},
        {'name': '2ª Planta', 'z_range': (7, 10.5)},
    ],
}

# Puntos de medida por defecto
DEFAULT_MEASUREMENT_POINTS = [
    {
        'id': 1,
        'name': 'Entrada del edificio',
        'floor': 'Planta Baja',
        'coords': (5, 2.5, 1.7),  # x, y, z
        'service_type': 'voice_data',
        'distance_to_antenna': 35,
    },
    {
        'id': 2,
        'name': 'Aula Segunda Planta',
        'floor': '2ª Planta',
        'coords': (40, 37.5, 8.5),
        'service_type': 'voice_data',
        'distance_to_antenna': 50,
    },
    {
        'id': 3,
        'name': 'Semisótano/Archivo',
        'floor': 'Semisótano',
        'coords': (47.5, 12.5, -2.5),
        'service_type': 'data_only',
        'distance_to_antenna': 55,
    },
]

# Rutas de salida
OUTPUT_PATHS = {
    'reports': 'results/',
    'figures': 'results/',
    'geojson': 'results/',
    'data': 'data/',
}
