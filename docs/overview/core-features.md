# Core Features

<br/>

!!! abstract "Core Features"
    The project covers two areas: **tests and their execution environments**, and **running tests and reviewing results**.

## Tests and execution environments

<br/>

| Feature | Use | Documentation |
| --- | --- | --- |
| Pytest CT | Run scenarios by TEST ID, including UART timing, USB and network loopback, and checks of the real Digilent and FT2232H equipment. | [Pytest](../pytest_framework.md) |
| Unittest | Verify framework and test tool behavior at the function level. | [Unittest](../unittest_framework.md) |
| Mock, QEMU, and HIL | Verify behavior without equipment, check firmware boot in emulation, and collect measurements on a hardware bench. | [Mock / QEMU / HIL](../architecture/mock-qemu-hil.md) |
| Fixtures | Assemble the device interfaces and instruments a test requires, and manage their connection and teardown. | [Fixtures](../test-framework/fixtures.md) |

## Running tests and reviewing results

<br/>

| Feature | Use | Documentation |
| --- | --- | --- |
| VS Code | Select a test in the Testing panel, or run a task by TEST ID and generate reports. | [VS Code operations](../test-operation/vscode.md) |
| AI Agent and MCP | Let a local agent inspect the environment, request a registered test, and receive structured results. | [AI Agent operations](../test-operation/ai-agent.md) |
| GitHub | Submit test requests through Issues, for one test or a whole equipment, and read the result in the Issue and on this site. | [GitHub](../test-operation/github-actions.md) |
| Results and reports | Save JSON and logs for each run, generate Markdown, analyze Pytest CT results with Ollama, and convert reports to HTML or DOCX with Pandoc. | [Report Pipeline](../architecture/report-pipeline.md) |
| Test Results database | Keep the results of the GitHub requests in DB Branches, separate from the source, and select a DB Branch on this site. | [Test Results Overview](../test-results/overview.md) |
