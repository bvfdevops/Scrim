"""Base para plugins (Fase 9).

Un plugin se registra y expone una lista de ICommand. El núcleo no conoce
ningún plugin concreto: el PluginManager los descubre y los conecta.

ESQUELETO DE DISEÑO — sin implementación todavía.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from scrim.core.contracts import ICommand


class PluginBase(ABC):
    name: str

    @abstractmethod
    def register(self) -> list[ICommand]:
        """Devuelve los comandos que aporta este plugin."""
        ...
