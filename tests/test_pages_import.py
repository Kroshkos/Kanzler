"""Тесты пакета pages/: реестр, реэкспорт ui, отсутствие циклов и SQL в UI."""

import ast
import importlib
import pathlib

import pytest

import pages
import ui
from pages import registry

PAGES_DIR = pathlib.Path(pages.__file__).parent


def test_registry_has_18_pages_all_classes():
    assert len(registry.PAGE_MODULES) == 18
    for name, cls in registry._LOADED.items():
        assert isinstance(cls, type), f"{name} не связан с классом"
        assert cls.__name__ == name


def test_get_page_returns_class():
    assert registry.get_page("KantslerApp") is pages.KantslerApp
    with pytest.raises(KeyError):
        registry.get_page("NoSuchPage")


def test_ui_reexports_same_classes():
    # обратная совместимость: from ui import LoginPage должен давать тот же класс
    for name in registry.PAGE_MODULES:
        assert getattr(ui, name) is registry.get_page(name)


@pytest.mark.parametrize("mod_name", sorted(set(registry.PAGE_MODULES.values())))
def test_page_modules_importable(mod_name):
    module = importlib.import_module(mod_name)
    for cls_name, owner in registry.PAGE_MODULES.items():
        if owner == mod_name:
            assert hasattr(module, cls_name)


def test_no_sql_in_page_modules():
    """UI-модули не должны содержать «сырой» SQL — только через repositories/database."""
    offenders = []
    for py in PAGES_DIR.glob("*.py"):
        if py.name in ("__init__.py", "registry.py"):
            continue
        tree = ast.parse(py.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                v = node.value.strip().upper()
                if v.startswith(("SELECT ", "INSERT INTO", "UPDATE ", "DELETE FROM")):
                    offenders.append((py.name, node.lineno, node.value[:50]))
    assert not offenders, f"Найден SQL в UI: {offenders}"


def test_all_classes_are_flet_controls():
    import flet as ft
    for cls in registry.PAGE_MODULES:
        assert issubclass(registry.get_page(cls), ft.Control)
