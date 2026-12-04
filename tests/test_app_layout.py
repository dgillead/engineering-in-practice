import importlib.util
import inspect
from pathlib import Path
from unittest.mock import Mock
from app.ui.chat import create_chat_handler


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def load_app_module():
    # app.py is shadowed by the app package, so load it by path
    spec = importlib.util.spec_from_file_location("app_entry", APP_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_demo_configures_chat_interface():
    # Arrange
    app_entry = load_app_module()
    chat_handler = create_chat_handler(Mock(), Mock())

    # Act
    demo = app_entry.build_demo(chat_handler)

    # Assert
    assert demo.title == "Engineering in Practice"
    assert len(demo.examples) == 4
    assert inspect.isgeneratorfunction(demo.fn)
