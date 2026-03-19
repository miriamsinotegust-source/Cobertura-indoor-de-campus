# Cobertura Indoor de Campus/Hospital
## Práctica 2: Análisis de Propagación de Señal en Edificios Multiplantas

Este proyecto proporciona una **solución completa en Python-Jupyter** para analizar y dimensionar cobertura de telecomunicaciones en edificios reales.

## 🎯 Objetivo

Evaluar si la cobertura de una antena externa (macrocelda) es suficiente para servicios de voz y datos en un edificio de varias plantas, considerando:
- Propagación outdoor (modelo COST231-Hata)
- Penetración indoor (fachada, paredes, forjados)
- Umbrales de servicio (voz, SMS, datos)

## 📦 Contenido

### Jupyter Notebook Principal
**`practica_2_cobertura_indoor.ipynb`** - Análisis interactivo completo con:
- Cálculo de pérdidas desglosadas
- Evaluación de cobertura en 3 puntos (entrada, aula 2ª planta, semisótano)
- Gráficas y croquis del edificio
- Comparación de frecuencias (700/800/1800/2100/2600 MHz)
- Propuesta de soluciones (DAS, repetidor, small cell)

### Módulos Python (`src/`)
- **`propagation.py`**: Modelos de propagación outdoor e indoor
- **`thresholds.py`**: Umbrales de servicio y presupuesto de enlace
- **`materials.py`**: Base de datos de pérdidas por materiales
- **`solutions.py`**: Evaluación y recomendación de soluciones
- **`interpolation.py`**: Interpolación espacial y exportación a QGIS
- **`utils.py`**: Utilidades, reportes y visualización
- **`example_campus.py`**: Script de ejemplo ejecutable

### Documentación
- **`README_PRACTICA.md`**: Guía detallada de uso
- **`config.py`**: Configuración global y constantes

## 🚀 Inicio Rápido

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Ejecutar el notebook (opción recomendada)
```bash
jupyter notebook practica_2_cobertura_indoor.ipynb
```

### 3. O ejecutar script de ejemplo
```bash
python src/example_campus.py
```

## 📊 Resultados

El sistema genera automáticamente:
- ✅ **Tabla de pérdidas** (CSV): desglose por tramo
- ✅ **Croquis del edificio** (PNG): ubicación de puntos de medida
- ✅ **Gráficas de cobertura** (PNG): comparativas visuales
- ✅ **Análisis de frecuencias** (PNG): impacto de diferentes bandas
- ✅ **Recomendación final**: necesidad de refuerzo indoor

Todos guardados en `results/`

## 🧮 Modelos Utilizados

| Aspecto | Modelo | Rango |
|--------|--------|-------|
| Propagación Outdoor | COST231-Hata | 800-2000 MHz, hasta 20 km |
| Penetración Fachada | Semi-empírico | 12-18 dB |
| Paredes Interiores | Semi-empírico | 3-5 dB por pared |
| Forjados/Techos | Semi-empírico | 12-18 dB |

## 🎓 Conceptos Reforzados

- Path Loss y presupuesto de enlace
- Penetración outdoor-to-indoor
- Umbrales de servicio para voz/SMS/datos
- Soluciones de cobertura indoor (DAS, repetidor, small cell, femtocell)
- Efecto de la frecuencia en propagación
- Interpolación espacial y mapeo de cobertura

## 📚 Referencias Normativas

- 3GPP TS 36.942: Requisitos RF para LTE
- ITU-R P.2040: Efectos de materiales de construcción
- ITU-R P.1238: Propagación indoor
- COST 231: Modelos de pérdida urbana
- GSMA Intelligence: Mejores prácticas de cobertura indoor

## 🗺️ Integración QGIS (Opcional)

Los módulos generan archivos GeoJSON compatibles con QGIS para visualización avanzada de cobertura.

## ⚙️ Personalización

Editable en el notebook o mediante `config.py`:
- Frecuencia de portadora
- Altura de antena
- Geometría del edificio
- Puntos de medida
- Materiales de construcción
- Bandas de frecuencia a comparar

## 📝 Entregables Típicos

1. **Tabla con pérdidas por tramo**
2. **Croquis del edificio con puntos medidos**
3. **Recomendación final**: cobertura macro suficiente o necesidad de refuerzo indoor

## 📖 Documentación Completa

Ver **`README_PRACTICA.md`** para:
- Descripción detallada de secciones
- Personalización avanzada
- Limitaciones del modelo
- Soporte técnico

## ✅ Requisitos Previos

- Python 3.7+
- Jupyter Notebook
- Librerías: NumPy, Pandas, Matplotlib, SciPy, Scikit-learn, GeoPandas, Shapely

Todo incluido en `requirements.txt`

## 📞 Soporte

Consultar comentarios en módulos Python y secciones del notebook para:
- Explicación de fórmulas
- Valores tipificados de pérdidas
- Umbrales de servicio
- Características de soluciones

---

**Versión**: 2.0  
**Material**: Educativo - Libre para uso académico  
**Última actualización**: Marzo 2026