"""
Base de datos de pérdidas por materiales y construcción.
"""

FACADE_MATERIALS = {
    'concrete_wall': {
        'loss_db': 12,
        'description': 'Pared de hormigón estándar',
        'range': (10, 15)
    },
    'reinforced_concrete': {
        'loss_db': 18,
        'description': 'Hormigón armado',
        'range': (15, 20)
    },
    'brick_wall': {
        'loss_db': 8,
        'description': 'Pared de ladrillo',
        'range': (7, 10)
    },
    'brick_concrete': {
        'loss_db': 12,
        'description': 'Ladrillo + cámara de aire + hormigón',
        'range': (12, 14)
    },
    'glass_metal': {
        'loss_db': 6,
        'description': 'Cortina de cristal y metal',
        'range': (5, 8)
    },
    'wood_frame': {
        'loss_db': 4,
        'description': 'Marco de madera',
        'range': (3, 6)
    },
}

INTERNAL_WALLS = {
    'brick': {
        'loss_db': 3,
        'description': 'Pared de ladrillo simple',
        'range': (2, 4)
    },
    'concrete': {
        'loss_db': 5,
        'description': 'Pared de hormigón',
        'range': (4, 6)
    },
    'plasterboard': {
        'loss_db': 2,
        'description': 'Placa de yeso (pladur)',
        'range': (1, 3)
    },
    'cavity_brick': {
        'loss_db': 5,
        'description': 'Ladrillo con cámara',
        'range': (4, 6)
    },
}

FLOORS_CEILINGS = {
    'concrete_slab': {
        'loss_db': 15,
        'description': 'Losa de hormigón (típica de oficinas)',
        'range': (12, 18)
    },
    'concrete_steel': {
        'loss_db': 18,
        'description': 'Hormigón con vigas de acero',
        'range': (16, 20)
    },
    'wood_frame': {
        'loss_db': 4,
        'description': 'Forjado de madera',
        'range': (3, 5)
    },
    'steel_deck': {
        'loss_db': 20,
        'description': 'Losa de acero',
        'range': (18, 22)
    },
}

# Coeficientes de dependencia con frecuencia
# Loss(f) = Loss_base * (1 + freq_coeff * (f - 1800))
FREQUENCY_COEFFICIENTS = {
    'facade': 0.002,
    'wall': 0.0005,
    'floor': 0.001,
}

# Referencias:
# [1] ITU-R P.2040: Effects of building materials and structures on radiowave propagation
# [2] 3GPP TR 36.942: Evolved Universal Terrestrial Radio Access (E-UTRA); Radio Frequency
# [3] GSMA Intelligence: Indoor Coverage Solutions

def get_loss_at_frequency(base_loss_db: float, frequency_mhz: float,
                         loss_type: str = 'facade') -> float:
    """
    Ajusta la pérdida según la frecuencia usando coeficientes ITU.
    
    Args:
        base_loss_db: Pérdida base en 1800 MHz (dB)
        frequency_mhz: Frecuencia en MHz
        loss_type: 'facade', 'wall', 'floor'
        
    Returns:
        Pérdida ajustada en dB
    """
    coeff = FREQUENCY_COEFFICIENTS.get(loss_type, 0.002)
    adjusted_loss = base_loss_db * (1 + coeff * (frequency_mhz - 1800))
    return adjusted_loss
