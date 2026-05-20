# Taller 3 — Informática 2: Introducción a la Informática Médica

**Universidad de Antioquia — Facultad de Ingeniería**  

**Integrantes:**
MIGUEL ANGEL GALAN SUESCA
LINA TATIANA CHAMORRO MENDOZA

---

## 1. Descripción del proyecto

Este proyecto consiste en una aplicación hecha en Python que permite leer archivos DICOM de forma automática, extraer la información importante que contienen y guardarla para que pueda consultarse fácilmente. Además, realiza un procesamiento básico de imágenes médicas. La idea es simular una parte del funcionamiento de un sistema PACS (como dcm4chee), haciendo que los datos clínicos almacenados en los archivos DICOM sean más fáciles de acceder y organizar.

Para desarrollarlo se utilizaron varias librerías de Python: pydicom para leer los archivos DICOM, numpy para trabajar y analizar los píxeles de las imágenes, pandas para organizar la información en tablas y opencv-python para realizar el procesamiento de imágenes. Todo el funcionamiento principal del programa está organizado dentro de una clase llamada ProcesadorDICOM, aplicando conceptos de Programación Orientada a Objetos.

## 2. DICOM y HL7

DICOM y HL7 son estándares usados en sistemas de salud, pero cada uno tiene una función diferente. DICOM se utiliza para almacenar y compartir imágenes médicas, como radiografías o tomografías, junto con los datos del paciente. En cambio, HL7 se usa para intercambiar información clínica y administrativa, como órdenes médicas, resultados o historias clínicas.

La principal diferencia es que DICOM maneja imágenes médicas, mientras que HL7 maneja información del paciente. Ambos trabajan juntos para que diferentes equipos y sistemas puedan compartir datos correctamente.


## 3. Ecualización de histograma y detección de bordes con Canny en imágenes médicas

### Ecualización de histograma (`cv2.equalizeHist`)

**Ventajas:**

Mejora el contraste y hace más visibles algunas estructuras.
Ayuda a visualizar mejor imágenes con poca calidad o baja exposición.
Es rápida y sencilla de aplicar.

**Limitaciones:**

1.Puede aumentar el ruido en algunas zonas.
2.Puede saturar regiones muy brillantes y perder detalles.
3.No diferencia entre información útil y ruido.

Puede ser perjudicial en: mamografías o imágenes donde pequeños detalles son importantes.

### Detección de bordes con Canny (`cv2.Canny`)
Se usaron los umbrales 50 y 150, una relación común que permite detectar tanto bordes suaves como bordes más definidos.

**Ventajas:**

1.Resalta contornos importantes de órganos o huesos.
2.Es útil para segmentación y análisis de estructuras.
3.Tiene cierta resistencia al ruido.

**Limitaciones:**

1.Depende mucho de los umbrales seleccionados.
2.Puede generar bordes falsos si hay mucho ruido.
3.Detecta cualquier borde, incluso artefactos.

Puede ser perjudicial en: imágenes con mucho ruido, como algunas resonancias, si no se hace un filtrado previo.


## 4. Dificultades encontradas e importancia de las herramientas Python

**Dificultades:**

--Diferentes tipos de archivos DICOM: Algunos archivos no tenían todos los datos necesarios (como nombre del paciente o descripción del estudio), por lo que fue necesario manejar valores faltantes.
--Archivos sin imágenes: Algunos archivos solo contenían información estructurada y no imágenes, por lo que se tuvo que controlar este caso para evitar errores.
--Profundidad de bits: Las imágenes DICOM manejan diferentes profundidades (12 o 16 bits), así que fue necesario convertirlas a un formato compatible con OpenCV.
--Archivos sin extensión .dcm: Algunos archivos no tenían una extensión identificable, por lo que se intentó leer cada archivo y manejar posibles errores si no era un DICOM válido.

**Importancia de las herramientas Python para análisis de datos médicos:**

Python se ha convertido en uno de los lenguajes más utilizados en informática médica debido a su facilidad de uso y a la gran cantidad de herramientas disponibles. Librerías como pydicom permiten leer y trabajar con archivos DICOM sin necesidad de software especializado. numpy facilita el manejo y análisis de los datos de las imágenes médicas, mientras que pandas ayuda a organizar la información y exportarla para su análisis o almacenamiento. Además, opencv ofrece herramientas para procesar imágenes y aplicar técnicas de visión computacional. La combinación de estas librerías permite desarrollar aplicaciones médicas de forma más sencilla, flexile y eficiente, simulando procesos similares a los usados en sistemas reales de almacenamiento y análisis de imágenes médicas.

---

## Estructura del repositorio

```
Taller3/
├── procesador_dicom.py       # Código principal
├── datos_prueba/             # Archivos DICOM de prueba
│   └── test_files/
├── resultados_procesados/    # Imágenes .png generadas (se crea al ejecutar)
├── metadatos_extraidos.csv   # CSV exportado (se crea al ejecutar)
└── README.md                 # Este archivo
```

## Cómo ejecutar

```bash
# 1. Crear entorno virtual e instalar dependencias
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install pydicom numpy pandas opencv-python

# 2. Ejecutar el procesador
python procesador_dicom.py
```

Los resultados se guardan en la carpeta `resultados_procesados/` y en `metadatos_extraidos.csv`.
