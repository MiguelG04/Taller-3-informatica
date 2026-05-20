import os
import pydicom
import numpy as np
import pandas as pd
import cv2

class ProcesadorDICOM:
    def __init__(self, ruta_directorio, ruta_salida="resultados_procesados"):
        """
        Inicializa el procesador con las rutas de entrada y salida.
        """
        self.ruta_directorio = ruta_directorio
        self.ruta_salida = ruta_salida
        self.archivos_dicom = []
        self.df_metadatos = pd.DataFrame()
        
        # Crear directorio de salida si no existe
        if not os.path.exists(self.ruta_salida):
            os.makedirs(self.ruta_salida)

    def cargar_archivos(self):
        """
        Escanear el directorio e identificar archivos DICOM válidos.
        """
        print(f"Escaneando el directorio: {self.ruta_directorio}...")
        if not os.path.isdir(self.ruta_directorio):
            print(f"Error: La ruta {self.ruta_directorio} no es un directorio válido.")
            return

        for raiz, _, archivos in os.walk(self.ruta_directorio):
            for archivo in archivos:
                ruta_completa = os.path.join(raiz, archivo)
                try:
                    # pydicom.dcmread() lee el archivo; force=True ayuda si no tiene el header estándar
                    ds = pydicom.dcmread(ruta_completa, force=False)
                    # Verificar si realmente contiene elementos DICOM mínimos
                    if "PatientID" in ds or "StudyInstanceUID" in ds:
                        self.archivos_dicom.append((ruta_completa, ds))
                except (pydicom.errors.InvalidDicomError, PermissionError, Exception):
                    # Manejo de archivos no válidos o corruptos sin detener la ejecución
                    continue
        
        print(f"Se cargaron exitosamente {len(self.archivos_dicom)} archivos DICOM.")

    def extraer_metadatos_y_analizar(self):
        """
        Extrae los tags solicitados, calcula la intensidad promedio con NumPy
        y procesa las imágenes con OpenCV.
        """
        lista_datos = []

        for ruta, ds in self.archivos_dicom:
            # 1. Extracción de Metadatos (Manejo de anonimización / tags ausentes)
            id_paciente = ds.get("PatientID", "Anonimizado/No disponible")
            nombre_paciente = str(ds.get("PatientName", "Anonimizado/No disponible"))
            id_estudio = ds.get("StudyInstanceUID", "No disponible")
            desc_estudio = ds.get("StudyDescription", "Sin descripción")
            fecha_estudio = ds.get("StudyDate", "Fecha no disponible")
            modalidad = ds.get("Modality", "Desconocida")
            filas = ds.get("Rows", "N/A")
            columnas = ds.get("Columns", "N/A")

            # Valores por defecto para el análisis de imagen
            intensidad_promedio = np.nan
            estado_procesamiento = "No imagen / No pixel_array"

            # 2. Análisis de imagen con NumPy y Procesamiento con OpenCV
            try:
                if hasattr(ds, "pixel_array"):
                    imagen_original = ds.pixel_array
                    
                    # Cálculo con NumPy (Intensidad promedio)
                    intensidad_promedio = float(np.mean(imagen_original))
                    
                    # Procesamiento OpenCV
                    nombre_base = os.path.splitext(os.path.basename(ruta))[0]
                    self._procesar_imagen_opencv(imagen_original, id_estudio, nombre_base)
                    estado_procesamiento = "Procesado correctamente"
            except Exception as e:
                estado_procesamiento = f"Error en procesamiento: {str(e)}"

            # Estructuración de la fila de datos
            datos_archivo = {
                "ID Paciente": id_paciente,
                "Nombre Paciente": nombre_paciente,
                "ID Estudio": id_estudio,
                "Descripción Estudio": desc_estudio,
                "Fecha Estudio": fecha_estudio,
                "Modalidad": modalidad,
                "Filas": filas,
                "Columnas": columnas,
                "IntensidadPromedio": intensidad_promedio,
                "Estado Procesamiento": estado_procesamiento
            }
            lista_datos.append(datos_archivo)

        # Guardar en el DataFrame de Pandas
        self.df_metadatos = pd.DataFrame(lista_datos)
        return self.df_metadatos

    def _procesar_imagen_opencv(self, img_array, id_estudio, nombre_archivo):
        """
        Método interno para normalizar, ecualizar, detectar bordes y guardar.
        """
        # --- Paso 1: Normalización a 8 bits ---
        img_min, img_max = img_array.min(), img_array.max()
        if img_max - img_min == 0:
            img_norm = np.zeros(img_array.shape, dtype=np.uint8)
        else:
            # Escalado lineal al rango [0, 255]
            img_norm = ((img_array - img_min) / (img_max - img_min) * 255).astype(np.uint8)

        # --- Paso 2: Ecualización del Histograma ---
        img_equ = cv2.equalizeHist(img_norm)

        # --- Paso 3: Detección de bordes con Canny ---
        # Se seleccionan umbrales 50 y 150 (Justificación en el informe teórico)
        img_edges = cv2.Canny(img_equ, threshold1=50, threshold2=150)

        # --- Paso 4: Guardado de resultados ---
        # Limpiar caracteres conflictivos del ID del estudio para usarlo de nombre
        id_seguro = str(id_estudio).replace(".", "_")[-15:] # Últimos 15 caracteres para no exceder longitud
        
        ruta_equ = os.path.join(self.ruta_salida, f"EQU_{nombre_archivo}_{id_seguro}.png")
        ruta_canny = os.path.join(self.ruta_salida, f"CANNY_{nombre_archivo}_{id_seguro}.png")

        cv2.imwrite(ruta_equ, img_equ)
        cv2.imwrite(ruta_canny, img_edges)


# --- Ejemplo de ejecución de la aplicación ---
if __name__ == "__main__":
    # NOTA: Cambia 'tu_ruta_de_archivos_dicom' por la carpeta donde tengas tus archivos .dcm
    ruta_datos = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos_prueba")
    
    procesador = ProcesadorDICOM(ruta_directorio=ruta_datos)
    procesador.cargar_archivos()
    df_resultados = procesador.extraer_metadatos_y_analizar()
    
    # Mostrar las primeras filas del DataFrame en consola
    print("\n--- DataFrame de Metadatos Generado ---")
    print(df_resultados.head())
    
    # Opcional: Exportar a CSV para verificar los datos de manera externa
    df_resultados.to_csv("metadatos_extraedidos.csv", index=False)
    print("\nResultados guardados en 'metadatos_extraedidos.csv' y las imágenes en la carpeta 'resultados_procesados'.")