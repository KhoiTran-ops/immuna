"""Immuna: a self-hardening payment firewall for AI agents.

Public API:
    from immuna import Firewall, Registry, compile_mandate
"""
from .firewall import Firewall
from .mandate import compile_mandate
from .registry import Registry

__all__ = ["Firewall", "Registry", "compile_mandate"]
__version__ = "0.1.0"
