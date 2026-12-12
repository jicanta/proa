"""Watchers: reglas determinísticas que convierten un Snapshot en Eventos."""

from app.watchers import calendar, drawdown, idle_cash, inactivity, rally

ALL = [idle_cash.check, drawdown.check, rally.check, calendar.check, inactivity.check]
