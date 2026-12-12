"""Watchers: reglas determinísticas que convierten un Snapshot en Eventos."""

from app.watchers import drawdown, idle_cash, rally

ALL = [idle_cash.check, drawdown.check, rally.check]
