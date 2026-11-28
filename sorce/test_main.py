import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main


class MainWindowDpiTests(unittest.TestCase):
    def test_enables_dpi_awareness_when_windows_process_is_unaware(self):
        user32 = SimpleNamespace(
            IsProcessDPIAware=Mock(return_value=0),
            SetProcessDPIAware=Mock(return_value=1),
        )
        with patch("main.os", SimpleNamespace(name="nt")), patch.object(
            main.ctypes,
            "windll",
            SimpleNamespace(user32=user32),
            create=True,
        ):
            main._prepare_window_dpi()

        user32.IsProcessDPIAware.assert_called_once_with()
        user32.SetProcessDPIAware.assert_called_once_with()

    def test_does_not_override_existing_windows_dpi_awareness(self):
        user32 = SimpleNamespace(
            IsProcessDPIAware=Mock(return_value=1),
            SetProcessDPIAware=Mock(return_value=1),
        )
        with patch("main.os", SimpleNamespace(name="nt")), patch.object(
            main.ctypes,
            "windll",
            SimpleNamespace(user32=user32),
            create=True,
        ):
            main._prepare_window_dpi()

        user32.SetProcessDPIAware.assert_not_called()

    def test_reports_windows_dpi_awareness_failure(self):
        user32 = SimpleNamespace(
            IsProcessDPIAware=Mock(return_value=0),
            SetProcessDPIAware=Mock(return_value=0),
        )
        with patch("main.os", SimpleNamespace(name="nt")), patch.object(
            main.ctypes,
            "windll",
            SimpleNamespace(user32=user32),
            create=True,
        ):
            with self.assertRaises(OSError):
                main._prepare_window_dpi()


if __name__ == "__main__":
    unittest.main()
