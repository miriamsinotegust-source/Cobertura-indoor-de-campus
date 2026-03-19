# Práctica 2: Cobertura Indoor de Campus/Hospital

## 📖 Descripción General

Sistema completo para análisis y dimensionamiento de cobertura de señal de telecomunicaciones en edificios de múltiples plantas. Evalúa si la cobertura de una antena externa macro es suficiente o si se requiere infraestructura adicional (DAS, repetidor, small cell).

## 🎯 Objetivos

1. **Calcular pérdidas totales** de propagación (outdoor + penetración indoor)
2. **Evaluar cobertura en puntos críticos** (entrada, aula, semisótano)
3. **Validar contra umbrales de servicio** (voz, SMS, datos)
4. **Proponer soluciones** si la cobertura es insuficiente
5. **Comparar impacto de diferentes bandas** de frecuencia

## 📁 Estructura del Proyecto

```
Cobertura-indoor-de-campus/
├── practica_2_cobertura_indoor.ipynb    # Notebook principal interactivo
├── README.md                             # Este archivo
├── requirements.txt                      # Dependencias Python
├── src/                                  # Módulos de cálculo
│   ├── propagation.py                   # Modelos de propagación
│   ├── thresholds.py                    # Umbrales de servicio
│   ├── materials.py                     # Pérdidas por materiales
│   ├── solutions.py                     # Evaluación de soluciones
│   ├── interpolation.py                 # Interpolación espacial
│   ├── utils.py                         # Utilidades y reportes
│   └── example_campus.py                # Script de ejemplo
├── data/                                # Datos de entrada
└── results/                             # Resultados (generados)
    ├── tabla_perdidas.csv
    ├── croquis_edificio.png
    ├── graficas_perdidas.png
    ├── analisis_frecuencias.png
    └── ...
```

## 🚀 Inicio Rápido

### 1. Instalación de Dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar el Notebook Interactivo

```bash
jupyter notebook practica_2_cobertura_indoor.ipynb
```

### 3. O ejecutar Script de Ejemplo

```bash
cd src
python example_campus.py
```

## 📊 Estructura de la Práctica

### Sección 1: Parámetros Iniciales
- Frecuencia de portadora (LTE 1800 MHz, UMTS 2100 MHz)
- Altura y ubicación de antena externa (20-25 m)
- Potencia transmitida (43 dBm típico)

### Sección 2: Geometría del Edificio
- Dimensiones: 60 × 50 × 10.5 m (ejemplo)
- Planta baja, plantas superiores, semisótano
- Materiales: hormigón, ladrillos, acero

### Sección 3: Puntos de Medida
Tres puntos según enunciado:
1. **Entrada del edificio** (acceso fácil)
2. **Aula de segunda planta** (profundidad máxima)
3. **Semisótano/Archivo** (peor cobertura)

### Sección 4: Cálculo de Pérdidas

#### Outdoor (modelo COST231-Hata)
- Distancia a antena externa
- Altura de antena (20-25 m)
- Frecuencia de portadora
- Entorno urbano

#### Penetración Indoor
- **Fachada**: 12-18 dB (hormigón armado)
- **Paredes interiores**: 3-5 dB cada una
- **Forjados/techos**: 12-18 dB cada uno
- **Variación con frecuencia**: +0.002 dB/MHz aproximadamente

### Sección 5: Evaluación de Umbrales

| Servicio | Umbral | Margen |
|----------|--------|--------|
| Voz (LTE) | -100 dBm | 10 dB |
| SMS | -102 dBm | 10 dB |
| Datos (browsing) | -85 dBm | 10 dB |
| VoIP | -95 dBm | 10 dB |

### Sección 6: Propuesta de Soluciones

| Solución | Mejora | Coste | Plazo |
|----------|--------|-------|-------|
| Optimización macro | +3-5 dB | €3-5k | 2-3 sem |
| Repetidor | +8-12 dB | €3k | 5 días |
| Small Cell | +12-15 dB | €8k | 10 días |
| DAS | +15-20 dB | €80k | 60 días |
| Femtocell | +10-12 dB | €1,5k | 2 días |

## 🧮 Modelos de Propagación

### Outdoor: COST231-Hata
Extensión ITU del modelo Hata para frecuencias 800-2000 MHz:

```
L50 = 69.55 + 26.16·log₁₀(f) - 13.82·log₁₀(h_tx) - a_rx + 
      (44.9 - 6.55·log₁₀(h_tx))·log₁₀(d) + C_m
```

Donde:
- f: frecuencia en MHz
- h_tx: altura antena TX en m
- a_rx: corrección por altura receptor
- d: distancia en km
- C_m: corrección por entorno (0 urbano)

### Indoor: Modelo Semi-Empírico
Pérdida total = L_outdoor + L_fachada + Σ(L_paredes) + Σ(L_forjados)

Con corrección por frecuencia:
```
L_ajustada = L_base · (1 + coeff · (f - 1800 MHz))
```

## 📈 Análisis de Frecuencias

Evaluación en 5 bandas (opcional):
- **700 MHz**: Menor atenuación, penetración profunda
- **800 MHz**: Buen compromiso
- **1800 MHz**: Portadora principal del ejercicio
- **2100 MHz**: UMTS backup
- **2600 MHz**: Mayor atenuación, penetración limitada

## 🗺️ Integración QGIS

Los módulos de interpolación generan:
- GeoJSON con puntos de medida
- Contornos de cobertura por zona
- Topología de DAS distribuida

Importarlos en QGIS:
```
Capa → Añadir capa → Vector → GeoJSON
```

## 📝 Entregables Generados

### 1. Tabla de Pérdidas (CSV)
Desglose completo:
- Pérdida outdoor
- Pérdida fachada
- Pérdida paredes/forjados
- Total y potencia recibida
- Comparación con umbral

### 2. Croquis del Edificio
Vista en planta con:
- Geometría del edificio
- Ubicación de puntos de medida
- Posición de antena externa
- Trayectos principales
- Indicación de estado (OK/INSUFICIENTE)

### 3. Gráficas Comparativas
- Desglose de pérdidas por punto
- Comparación Potencia RX vs Umbral
- Análisis de cada banda de frecuencia

### 4. Recomendación Final
- Resumen de cobertura
- Puntos críticos
- Soluciones propuestas
- Análisis coste-beneficio

## 🔧 Personalización

### Modificar Parámetros del Edificio

Editar en el notebook las características:

```python
# En sección "Parámetros de Portadora"
FREQUENCY_MHZ = 1800  # Cambiar a 2100, 700, etc.
ANTENNA_HEIGHT_M = 25  # Altura de antena en m
TX_POWER_DBM = 43  # Potencia en dBm
```

### Añadir Puntos de Medida Adicionales

```python
measurement_points.append({
    'location': 'Nuevo punto',
    'x': 30, 'y': 25, 'z': 5,
    'distance_m': 40,
    'num_internal_walls': 1,
    'num_floors': 0,
})
```

### Cambiar Materiales de Construcción

En `src/materials.py`:
- `FACADE_MATERIALS`: características de fachada
- `INTERNAL_WALLS`: tipos de paredes
- `FLOORS_CEILINGS`: tipos de forjados

## 📚 Referencias Normativas

- **3GPP TS 36.942**: Radio Frequency requirements for LTE
- **ITU-R P.2040**: Effects of building materials on radiowave propagation
- **ITU-R P.1238**: Propagation data and prediction methods for fixed indoor communication
- **COST 231**: Urban transmission loss models
- **GSMA Intelligence**: Best practices for indoor coverage

## 🎓 Conceptos Clave Reforzados

- **Path Loss**: cálculo de pérdida de trayecto
- **Penetración indoor**: efecto de fachada, paredes, forjados
- **Modelo de propagación**: COST231-Hata outdoor
- **Budget de enlace**: presupuesto de potencia
- **Umbrales de servicio**: requisitos por tipo de servicio (voz/datos)
- **Soluciones de cobertura**: DAS, repetidor, small cell, femtocell
- **Efecto de frecuencia**: comparación entre bandas
- **Interpolación espacial**: mapeo de cobertura (opcional QGIS)

## ⚖️ Limitaciones del Modelo

- Valores de pérdida son aproximaciones tipificadas
- No considera desvanecimiento por multipath
- Ganancias de antena son valores nominales
- Sin análisis de interferencia
- Sin control dinámico de potencia
- Geometría simplificada del edificio

## 📞 Soporte

Para cuestiones sobre:
- **Modelos de propagación**: ver comentarios en `propagation.py`
- **Pérdidas de materiales**: datos en `materials.py`
- **Umbrales de servicio**: referencias en `thresholds.py`
- **Soluciones técnicas**: detalles en `solutions.py`

## 📄 Licencia

Material educativo para propósitos académicos. Libre uso y modificación para fines docentes.

---

**Última actualización**: Marzo 2026  
**Versión**: 2.0  
**Autor**: Sistema de análisis de cobertura indoor
