import importlib
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from test_programs.pytest.conftest import effective_fixture_mode, fixture_registry
from test_programs.pytest.fixtures.compose import connected
from test_envs.tools.test_catalog import catalog_tests


TEST_MODULES = tuple(
    ".".join(Path(test["test_path"]).with_suffix("").parts)
    for test in catalog_tests()
)


def _fixture_request(option: str, marker_mode: str = "mock") -> SimpleNamespace:
    marker = SimpleNamespace(kwargs={"fixture_id": "FIXTURE-001", "fixture_mode": marker_mode})
    return SimpleNamespace(
        config=SimpleNamespace(getoption=lambda name: option),
        node=SimpleNamespace(get_closest_marker=lambda name: marker),
    )


class FixtureContractTests(unittest.TestCase):
    def test_cli_fixture_mode_overrides_marker(self) -> None:
        with patch.dict("os.environ", {"PYTEST_HIL_ALLOW": "true"}):
            self.assertEqual(effective_fixture_mode(_fixture_request("hil")), "hil")

    def test_hil_requires_permission_from_cli_and_marker(self) -> None:
        for option, marker_mode in (("hil", "mock"), ("marker", "hil")):
            for value in ("", "false"):
                with self.subTest(option=option, value=value), patch.dict(
                    "os.environ", {"PYTEST_HIL_ALLOW": value}
                ), self.assertRaisesRegex(pytest.fail.Exception, "PYTEST_HIL_ALLOW=true"):
                    effective_fixture_mode(_fixture_request(option, marker_mode))

    def test_mock_does_not_require_hil_permission(self) -> None:
        with patch.dict("os.environ", {"PYTEST_HIL_ALLOW": "false"}):
            self.assertEqual(effective_fixture_mode(_fixture_request("mock", "hil")), "mock")

    def test_marker_fixture_mode_is_default(self) -> None:
        self.assertEqual(effective_fixture_mode(_fixture_request("marker")), "mock")

    def test_ct_markers_define_fixture_selection(self) -> None:
        test_ids: set[str] = set()
        fixture_ids: set[str] = set()
        for module_name in TEST_MODULES:
            module = importlib.import_module(module_name)
            test_functions = [
                value
                for name, value in vars(module).items()
                if name.startswith("test_") and callable(value)
            ]
            self.assertEqual(len(test_functions), 1)
            markers = getattr(test_functions[0], "pytestmark", [])
            marker = next(item for item in markers if item.name == "ct")
            self.assertEqual(marker.kwargs["fixture_mode"], "mock")
            self.assertIn(marker.kwargs["category"], {"communication", "functional", "timing"})
            self.assertNotIn("interface", marker.kwargs)
            self.assertNotIn("equipment", marker.kwargs)
            self.assertIn("test_prompt", marker.kwargs)
            test_ids.add(marker.kwargs["test_id"])
            fixture_ids.add(marker.kwargs["fixture_id"])

        self.assertEqual(test_ids, {test["test_id"] for test in catalog_tests()})
        self.assertEqual(fixture_ids, {test["fixture_id"] for test in catalog_tests()})

    def test_fixture_meta_defines_tools_and_modes(self) -> None:
        registry = fixture_registry()
        self.assertEqual(registry["FIXTURE-001"]["interfaces"], ["UART"])
        self.assertEqual(registry["FIXTURE-001"]["equipments"], ["Saleae"])
        self.assertEqual(registry["FIXTURE-002"]["interfaces"], ["USB"])
        self.assertEqual(registry["FIXTURE-002"]["equipments"], ["Digilent"])
        self.assertEqual(registry["FIXTURE-003"]["interfaces"], ["Network"])
        self.assertEqual(registry["FIXTURE-003"]["equipments"], [])
        for meta in registry.values():
            self.assertIsInstance(meta["modes"]["mock"]["enabled"], bool)
            self.assertIsInstance(meta["modes"]["hil"]["enabled"], bool)

    def test_catalog_covers_single_and_combined_fixtures(self) -> None:
        registry = fixture_registry()
        sizes = {
            (min(len(meta["interfaces"]), 2), min(len(meta["equipments"]), 2))
            for meta in (registry[test["fixture_id"]] for test in catalog_tests())
        }
        self.assertEqual(sizes, {(0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2)})

    def test_connected_releases_parts_in_reverse_order(self) -> None:
        events: list[str] = []

        def part(name: str, fails: bool = False) -> SimpleNamespace:
            def connect() -> None:
                if fails:
                    raise RuntimeError(name)
                events.append(f"+{name}")

            return SimpleNamespace(connect=connect, disconnect=lambda: events.append(f"-{name}"))

        with connected(part("a"), part("b")):
            events.append("test")
        self.assertEqual(events, ["+a", "+b", "test", "-b", "-a"])
        events.clear()
        with self.assertRaisesRegex(RuntimeError, "c"), connected(part("a"), part("b"), part("c", fails=True)):
            self.fail("The test must not start")
        self.assertEqual(events, ["+a", "+b", "-b", "-a"])

    def test_test_cases_import_pytest_fixtures(self) -> None:
        expected = {
            module_name: {test["fixture_id"].lower().replace("-", "_")}
            for module_name, test in zip(TEST_MODULES, catalog_tests())
        }
        for module_name, fixture_names in expected.items():
            module = importlib.import_module(module_name)
            for fixture_name in fixture_names:
                fixture = getattr(module, fixture_name)
                self.assertIsNotNone(getattr(fixture, "_fixture_function_marker", None))

    def test_legacy_config_catalog_is_not_used(self) -> None:
        self.assertFalse(Path("test_envs/configs/pytest").exists())

    def test_mock_implementations_remain_available(self) -> None:
        modules_and_classes = {
            "test_programs.pytest.test_interfaces.uart": "MockUARTInterface",
            "test_programs.pytest.test_interfaces.usb": "MockUSBInterface",
            "test_programs.pytest.test_interfaces.network": "MockNetworkInterface",
            "test_programs.pytest.test_interfaces.jtag": "MockJTAGInterface",
            "test_programs.pytest.test_equipments.saleae": "MockSaleaeController",
            "test_programs.pytest.test_equipments.digilent": "MockDigilentController",
            "test_programs.pytest.test_equipments.fpga": "MockFPGAController",
        }
        for module_name, class_name in modules_and_classes.items():
            self.assertTrue(hasattr(importlib.import_module(module_name), class_name))


if __name__ == "__main__":
    unittest.main()
