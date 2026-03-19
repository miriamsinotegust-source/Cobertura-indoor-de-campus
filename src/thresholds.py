"""
Umbrales de servicio para voz y datos.
Define los niveles de señal mínimos requeridos en función del servicio.
"""

from typing import Dict, Tuple

class ServiceThresholds:
    """Umbrales de receptor mínimos según servicio y tecnología."""
    
    # Umbrales de receptor mínimo (dBm) con 3GPP guidelines
    THRESHOLDS_DBM = {
        'LTE': {
            'voice_reliable': -100,      # Llamadas de voz confiables
            'voice_marginal': -95,       # Voz con calidad degradada
            'voice_minimum': -90,        # Voz mínima
            'sms': -102,                 # Mensajería SMS
            'data_mbps': {
                'browsing': -85,         # Navegación web
                'video': -80,            # Video streaming
                'voip': -95,             # VoIP
                'iot': -110,             # IoT/M2M
            }
        },
        'UMTS': {
            'voice_reliable': -95,
            'voice_marginal': -90,
            'voice_minimum': -85,
            'sms': -100,
            'data_mbps': {
                'browsing': -80,
                'video': -75,
                'voip': -90,
                'iot': -105,
            }
        },
        'GSM': {
            'voice_reliable': -95,
            'voice_marginal': -90,
            'voice_minimum': -80,
            'sms': -100,
            'data_mbps': {
                'browsing': -75,
                'data': -85,
            }
        }
    }
    
    # Márgenes de desvanecimiento (dB) para confiabilidad
    FADE_MARGINS = {
        'urban_outdoor': 3,         # Muy poca variación espacial
        'urban_indoor': 10,         # Variación por paredes
        'suburban': 5,              # Variación media
        'indoor_line_of_sight': 8,  # Línea de vista indoor
        'indoor_non_los': 15,       # Sin línea de vista indoor
    }
    
    @staticmethod
    def get_threshold(technology: str, service: str,
                     quality: str = 'reliable') -> float:
        """
        Obtiene el umbral de receptor mínimo.
        
        Args:
            technology: 'LTE', 'UMTS', 'GSM'
            service: 'voice', 'sms', 'data', 'voip', 'browsing', 'video', 'iot'
            quality: 'reliable', 'marginal', 'minimum'
            
        Returns:
            Potencia mínima en dBm
        """
        thresholds = ServiceThresholds.THRESHOLDS_DBM.get(technology, {})
        
        if service == 'voice':
            key = f'voice_{quality}'
            return thresholds.get(key, -95)
        elif service == 'sms':
            return thresholds.get('sms', -100)
        elif service in ['data', 'browsing', 'video', 'voip', 'iot']:
            data_thresholds = thresholds.get('data_mbps', {})
            return data_thresholds.get(service, -85)
        else:
            return -95  # Por defecto
    
    @staticmethod
    def check_coverage(rxpower_dbm: float, technology: str,
                      service: str, environment: str = 'indoor_non_los') -> Dict:
        """
        Verifica si la potencia recibida es suficiente con margen.
        
        Args:
            rxpower_dbm: Potencia recibida en dBm
            technology: 'LTE', 'UMTS', 'GSM'
            service: Tipo de servicio
            environment: Entorno para margen de desvanecimiento
            
        Returns:
            Diccionario con análisis de cobertura
        """
        threshold = ServiceThresholds.get_threshold(technology, service)
        fade_margin = ServiceThresholds.FADE_MARGINS.get(environment, 10)
        
        threshold_with_margin = threshold - fade_margin
        
        result = {
            'threshold_dbm': threshold,
            'fade_margin_db': fade_margin,
            'threshold_with_margin_dbm': threshold_with_margin,
            'rxpower_dbm': rxpower_dbm,
            'margin_db': rxpower_dbm - threshold_with_margin,
            'has_coverage': rxpower_dbm >= threshold_with_margin,
            'status': 'OK' if rxpower_dbm >= threshold_with_margin else 'NO COBERTURA'
        }
        
        if result['margin_db'] < 0:
            result['shortfall_db'] = abs(result['margin_db'])
        else:
            result['shortfall_db'] = 0
        
        return result


class PowerBudget:
    """Análisis de presupuesto de enlace (Link Budget)."""
    
    @staticmethod
    def calculate_rxpower(tx_power_dbm: float, tx_gain_dbi: float,
                         rx_gain_dbi: float, path_loss_db: float) -> float:
        """
        Calcula la potencia recibida.
        
        Args:
            tx_power_dbm: Potencia transmitida en dBm
            tx_gain_dbi: Ganancia de antena TX en dBi
            rx_gain_dbi: Ganancia de antena RX en dBi
            path_loss_db: Pérdida de trayecto en dB
            
        Returns:
            Potencia recibida en dBm
        """
        # P_rx = P_tx + G_tx + G_rx - L
        rxpower = tx_power_dbm + tx_gain_dbi + rx_gain_dbi - path_loss_db
        return rxpower
    
    @staticmethod
    def calculate_link_budget(tx_power_dbm: float, tx_gain_dbi: float,
                            rx_gain_dbi: float, rx_noise_figure_db: float,
                            path_loss_db: float, technology: str,
                            service: str) -> Dict:
        """
        Calcula el presupuesto de enlace completo.
        
        Args:
            tx_power_dbm: Potencia TX en dBm
            tx_gain_dbi: Ganancia antena TX en dBi
            rx_gain_dbi: Ganancia antena RX en dBi
            rx_noise_figure_db: Figura de ruido del receptor en dB
            path_loss_db: Pérdida de trayecto en dB
            technology: 'LTE', 'UMTS', 'GSM'
            service: Tipo de servicio
            
        Returns:
            Detalles del presupuesto de enlace
        """
        rxpower = PowerBudget.calculate_rxpower(tx_power_dbm, tx_gain_dbi,
                                               rx_gain_dbi, path_loss_db)
        
        threshold = ServiceThresholds.get_threshold(technology, service)
        
        result = {
            'tx_power_dbm': tx_power_dbm,
            'tx_gain_dbi': tx_gain_dbi,
            'rx_gain_dbi': rx_gain_dbi,
            'path_loss_db': path_loss_db,
            'eir_dbm': tx_power_dbm + tx_gain_dbi,  # EIRP
            'rxpower_dbm': rxpower,
            'sensitivity_dbm': threshold,
            'margin_db': rxpower - threshold,
            'has_margin': rxpower > threshold,
        }
        
        return result


# Valores típicos de antenas indoor/outdoor
ANTENNA_GAINS = {
    'external_omnidirectional': 2,          # dBi
    'external_directional': 8,              # dBi (Yagi)
    'internal_smartphone': 0,               # dBi (referencia isotrópica)
    'internal_laptop': 2,                   # dBi
    'internal_omnidirectional': 2,          # dBi (integrada)
    'das_antenna': 0,                       # dBi
    'repeater_antenna': 2,                  # dBi
}

# Ruido de receptores típicos
RECEIVER_NOISE_FIGURES = {
    'modern_smartphone': 6,                 # dB (buena RF)
    'old_phone': 9,                         # dB (peor sensibilidad)
    'lte_ue': 7,                           # dB (industrial)
    'wifi': 5,                              # dB
}

# Potencias transmitidas típicas
TX_POWERS = {
    'macro_cell': 43,                       # dBm (20W)
    'micro_cell': 30,                       # dBm (1W)
    'small_cell': 20,                       # dBm (100 mW)
    'femtocell': 17,                        # dBm (50 mW)
    'smartphone': 23,                       # dBm (200 mW)
    'lte_cat_m1': 23,                       # dBm
    'lte_nb_iot': 23,                       # dBm
}
