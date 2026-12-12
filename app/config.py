"""Parámetros del producto. Los umbrales personalizados salen del perfil; estos son las bases."""

import os

# Inflación mensual del INDEC (octubre 2026: 2,2%). Actualizar con el dato del 15/12.
INFLACION_MENSUAL = float(os.environ.get("INFLACION_MENSUAL", "0.022"))

# Plata parada (AGENTS.md §2.3)
IDLE_MIN_ARS = 15_000
IDLE_PCT_OF_ACCOUNT = 0.02
IDLE_MIN_BUSINESS_DAYS = 3
IDLE_SOFT_FLOOR_ARS = 1_000
IDLE_SOFT_DAYS = 7

# Anti-euforia (AGENTS.md §2.6)
RALLY_MIN_GAIN = 0.15

# Antipánico (AGENTS.md §2.7): umbral de caída según temperamento, escalado por volatilidad
DRAWDOWN_NERVIOSO = -0.05
DRAWDOWN_HOLDER = -0.15
DRAWDOWN_WINDOW = 5
VOL_REF_DIARIA = 0.02
