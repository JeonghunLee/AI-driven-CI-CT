import os
import sys
import unittest
from unittest.mock import patch

from mcp import Client, StdioServerParameters

from test_envs.mcp_server.runner import TestRequest as MCPTestRequest
from test_envs.mcp_server.runner import (
    _pytest_command,
    all_test_lists,
    ollama_test_plan,
    ollama_test_plan_path,
    ollama_test_rules,
    pytest_test_list,
    run_ollama_test_plan,
    run_test,
    unittest_test_list,
    update_mkdocs,
)
from test_envs.mcp_server.server import mcp
from test_envs.tools.test_catalog import catalog_tests


class MCPRunnerTests(unittest.TestCase):
    def test_pytest_list_exposes_allowlisted_ids_and_hil_gate(self) -> None:
        with patch.dict(os.environ, {"PYTEST_HIL_ALLOW": "false"}):
            value = pytest_test_list()

        self.assertEqual(
            [item["test_id"] for item in value["test_ids"]],
            [item["test_id"] for item in catalog_tests()],
        )
        self.assertFalse(value["pytest_hil_allow"])

    def test_unittest_list_exposes_extension_scopes(self) -> None:
        scopes = {item["scope"] for item in unittest_test_list()["scopes"]}
        self.assertEqual(
            scopes,
            {"all", "ct_framework_python", "python", "c_cpp", "firmware", "common"},
        )
        self.assertIn("pytest", all_test_lists())

    def test_pytest_command_uses_allowlisted_arguments_without_a_shell(self) -> None:
        command = _pytest_command(
            MCPTestRequest(
                test_type="pytest",
                test_id="CT-USB-001",
                fixture_mode="mock",
                coverage="html",
            )
        )

        self.assertIn("CT-USB-001", command)
        self.assertIn("mock", command)
        self.assertIn("--cov-report=html", command)

    def test_hil_requires_explicit_pytest_opt_in(self) -> None:
        request = MCPTestRequest(
            test_type="pytest",
            test_id=catalog_tests()[0]["test_id"],
            fixture_mode="hil",
        )
        with patch.dict(os.environ, {"PYTEST_HIL_ALLOW": "false"}):
            with self.assertRaisesRegex(PermissionError, "PYTEST_HIL_ALLOW"):
                run_test(request)

    def test_mkdocs_update_requires_explicit_opt_in(self) -> None:
        with patch.dict(os.environ, {"MKDOC_UPDATE": "false"}):
            with self.assertRaisesRegex(PermissionError, "MKDOC_UPDATE"):
                update_mkdocs("unittest")

    def test_rejects_unknown_test_id_before_starting_process(self) -> None:
        request = MCPTestRequest(test_type="pytest", test_id="CT-UNKNOWN-999")
        with self.assertRaisesRegex(ValueError, "test_id"):
            run_test(request)

    def test_ollama_test_plan_uses_allowlisted_targets_and_reports(self) -> None:
        plan = ollama_test_plan()
        self.assertEqual(plan["selection"]["pytest"]["test_ids"], ["CT-UART-001"])
        self.assertEqual(plan["selection"]["unittest"]["scopes"], ["ct_framework_python"])
        self.assertTrue(plan["reports"]["markdown"])
        self.assertEqual(plan["reports"]["pandoc"], "both")

    def test_each_rule_file_is_a_command(self) -> None:
        self.assertEqual(list(ollama_test_rules()), ["all", "uart"])
        for name in ("default", *ollama_test_rules()):
            self.assertIn("selection", ollama_test_plan(name))
        self.assertEqual(ollama_test_plan_path("default"), ollama_test_plan_path("uart"))
        self.assertEqual(ollama_test_plan("all")["selection"]["pytest"]["mode"], "all")
        for name in ("unknown", "../config_ollama"):
            with self.assertRaisesRegex(ValueError, "Ollama test command"):
                ollama_test_plan(name)

    def test_ollama_test_plan_reports_progress_for_each_request(self) -> None:
        progress: list[str] = []
        with patch(
            "test_envs.mcp_server.runner.build_check",
            return_value={"ollama": {"available": True, "selected_model_installed": True, "selected_model": "deepseek-r1:7b"}},
        ), patch("test_envs.mcp_server.runner.run_test", return_value={"status": "PASS"}):
            run_ollama_test_plan(progress=progress.append)
        self.assertIn("Workflow started: 2 test request(s), Pandoc=both", progress)
        self.assertIn("[1/2] Pytest CT-UART-001: PASS", progress)
        self.assertIn("[2/2] Unittest ct_framework_python: PASS", progress)
        self.assertEqual(progress[-1], "Workflow completed")


class MCPServerContractTests(unittest.IsolatedAsyncioTestCase):
    def test_server_advertises_the_workspace_logo(self) -> None:
        initialization = mcp._lowlevel_server.create_initialization_options()

        self.assertEqual(initialization.title, "AI-driven CI/CT MCP Server")
        self.assertEqual(initialization.icons[0].mime_type, "image/jpeg")
        self.assertTrue(initialization.icons[0].src.startswith("data:image/jpeg;base64,"))

    async def test_client_discovers_and_calls_test_inventory(self) -> None:
        async with Client(mcp) as client:
            tools = await client.list_tools()
            result = await client.call_tool("get_test_list_all", {})

        self.assertEqual(
            {tool.name for tool in tools.tools},
            {
                "get_test_envs",
                "get_test_list_pytest",
                "get_test_list_unittest",
                "get_test_list_all",
                "get_ollama_test_plan",
                "run_ollama_test_workflow",
                "run_test_pytest",
                "run_test_unittest",
                "run_test_all",
                "update_latest_result",
                "update_mkdocs",
            },
        )
        self.assertEqual(
            [item["test_id"] for item in result.structured_content["pytest"]["test_ids"]],
            [item["test_id"] for item in catalog_tests()],
        )

    @unittest.skipUnless(
        os.getenv("AI_CT_RUN_STDIO_TEST", "false").lower() == "true",
        "set AI_CT_RUN_STDIO_TEST=true to launch the external stdio process",
    )
    async def test_stdio_client_launches_external_server_process(self) -> None:
        parameters = StdioServerParameters(
            command=sys.executable,
            args=["-m", "test_envs.mcp_server"],
            cwd=os.getcwd(),
            env={"PYTEST_HIL_ALLOW": "false", "MKDOC_UPDATE": "false"},
        )
        async with Client(parameters) as client:
            tools = await client.list_tools()

        self.assertIn("run_test_pytest", {tool.name for tool in tools.tools})


if __name__ == "__main__":
    unittest.main()
