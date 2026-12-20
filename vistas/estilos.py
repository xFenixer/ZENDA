import os

# Ruta del logo de Zenda dentro de ControlFinancieroApp/imagenes/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_LOGO_JPEG = os.path.join(BASE_DIR, "imagenes", "zenda.jpeg")
RUTA_LOGO_JPG = os.path.join(BASE_DIR, "imagenes", "zenda.jpg")
RUTA_ICO_ZENDA = os.path.join(BASE_DIR, "imagenes", "zenda.ico")
RUTA_LOGO_ZENDA = RUTA_LOGO_JPEG if os.path.exists(RUTA_LOGO_JPEG) else RUTA_LOGO_JPG

# Paleta de colores oficial de Zenda (finanzas personales)
BG_PRINCIPAL = "#F7F9F8"
BG_CARD = "#FFFFFF"
BG_SIDEBAR = "#111827"
BG_SIDEBAR_HOVER = "#1F2937"
BG_SIDEBAR_ACTIVO = "#0D7A5F"

TEXTO_OSCURO = "#111827"
TEXTO_SUAVE = "#4B5563"
TEXTO_BLANCO = "#FFFFFF"

COLOR_INGRESO = "#0D7A5F"     # Esmeralda profundo Zenda
COLOR_MENTA = "#2ED087"       # Menta brillante Zenda
COLOR_GASTO = "#DC2626"       # Alerta / gasto
COLOR_EXITO = "#16A34A"       # Ingreso / meta cumplida
COLOR_ALERTA = "#D97706"      # Pendiente / advertencia
COLOR_BORDE = "#E5E7EB"       # Divisor sutil

FUENTE_TITULO = ("Segoe UI", 16, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 12, "bold")
FUENTE_NORMAL = ("Segoe UI", 10)
FUENTE_NEGRITA = ("Segoe UI", 10, "bold")
FUENTE_MONTO_GRANDE = ("Segoe UI", 22, "bold")