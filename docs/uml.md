# UML Class Diagram & Design Seams

## 1. Class Diagram

```mermaid
classDiagram
    %% === Entrypoints (Composition Roots) ===
    class SandboxCLI {
        <<entrypoint: uv run sandbox>>
        +main(argv) int
    }

    class MBPPEntrypoint {
        <<entrypoint: python -m agent_mbpp>>
        +main(argv) int
    }

    class SWEBenchEntrypoint {
        <<entrypoint: python -m agent_swebench>>
        +main(argv) int
    }

    %% === Orchestration ===
    class Agent {
        <<Protocol>>
        +run(task: TaskInput) SolutionOutput
    }

    class CodeAgent {
        -llm: LLMProvider
        -sandbox: SandboxController
        -extractor: ExtractorChain
        -limits: ExecutionLimits
        +run(task: TaskInput) SolutionOutput
        +step(state: AgentState) StepMetrics
    }

    class PipelineAgent {
        -stages: list~Agent~
        +run(task: TaskInput) SolutionOutput
    }

    %% === LLM Layer ===
    class LLMProvider {
        <<Protocol>>
        +generate(messages, stop_sequences, max_tokens) LLMResponse
    }

    class OpenAICompatClient {
        -provider_url: str
        -model_name: str
        -key_pool: KeyPool
        +generate(messages, stop_sequences, max_tokens) LLMResponse
    }

    class KeyPool {
        -keys: list~str~
        -cooldowns: dict~str, float~
        +acquire() str
        +mark_rate_limited(key: str, retry_after: float)
    }

    %% === Extraction Layer ===
    class CodeExtractor {
        <<Protocol>>
        +extract(text: str) ExtractionResult
    }

    class ExtractorChain {
        -extractors: list~CodeExtractor~
        +extract(text: str) ExtractionResult
    }

    class PythonBlockExtractor
    class XmlToolExtractor
    class JsonToolExtractor
    class ReActExtractor

    %% === Sandbox & Docker ===
    class SandboxController {
        -config: SandboxConfig
        -launcher: WorkerLauncher
        -mcp_client: MCPClientAdapter
        +start()
        +execute(code: str) ExecutionResult
        +build_manual() str
        +close()
    }

    class WorkerLauncher {
        <<Protocol>>
        +start(config: SandboxConfig) WorkerHandle
        +kill(handle: WorkerHandle)
    }

    class LocalSubprocessLauncher
    class DockerWorkerLauncher {
        -container: ContainerManager
    }

    class ContainerManager {
        -image: str
        -container_id: str
        +start(network_none: bool, memory_mb: int)
        +exec(cmd: list~str~) ExecResult
        +copy_in(src: str, dst: str)
        +cleanup()
    }

    class MCPClientAdapter {
        +connect_stdio(cmd: str)
        +connect_http(url: str)
        +list_tools() list~ToolSchema~
        +call_tool(name: str, args: dict) str
    }

    %% === Data Models (Pydantic) ===
    class SolutionOutput {
        <<BaseModel>>
        +task_id: str
        +benchmark: str
        +success: bool
        +solution: str
        +system_prompt: str
        +iterations: int
        +total_requests: int
        +total_input_tokens: int
        +total_output_tokens: int
        +total_time_seconds: float
        +steps: list~StepMetrics~
        +error: str
    }

    %% === Entrypoint Wiring ===
    SandboxCLI ..> SandboxController : builds & runs REPL
    SandboxCLI ..> LocalSubprocessLauncher : selects

    MBPPEntrypoint ..> CodeAgent : builds & runs
    MBPPEntrypoint ..> LocalSubprocessLauncher : selects

    SWEBenchEntrypoint ..> CodeAgent : builds & runs
    SWEBenchEntrypoint ..> ContainerManager : owns lifecycle
    SWEBenchEntrypoint ..> DockerWorkerLauncher : selects

    %% === Core Relationships ===
    Agent <|.. CodeAgent
    Agent <|.. PipelineAgent
    PipelineAgent o-- Agent : composes

    CodeAgent --> LLMProvider
    CodeAgent --> ExtractorChain
    CodeAgent --> SandboxController
    CodeAgent ..> SolutionOutput : returns

    LLMProvider <|.. OpenAICompatClient
    OpenAICompatClient --> KeyPool

    CodeExtractor <|.. PythonBlockExtractor
    CodeExtractor <|.. XmlToolExtractor
    CodeExtractor <|.. JsonToolExtractor
    CodeExtractor <|.. ReActExtractor
    ExtractorChain o-- CodeExtractor : tries in order

    SandboxController --> WorkerLauncher
    SandboxController --> MCPClientAdapter
    WorkerLauncher <|.. LocalSubprocessLauncher
    WorkerLauncher <|.. DockerWorkerLauncher
    DockerWorkerLauncher --> ContainerManager
```

---

## 2. Reading the Relationships & Seams

- **Entrypoints (`..>`) — Composition Roots:** `SandboxCLI`, `MBPPEntrypoint`, and `SWEBenchEntrypoint` are the only places that pick concrete implementations (`LocalSubprocessLauncher` vs `DockerWorkerLauncher`, MBPP vs SWE-bench limits and MCP servers).
- **Implements (`<|..`) — Protocols:**
  - `Agent` lets `CodeAgent` (single agent) and `PipelineAgent` (multi-agent) be swapped transparently.
  - `WorkerLauncher` lets `SandboxController` run `worker.py` either in a local subprocess or inside a SWE-bench Docker container with zero branching.
  - `CodeExtractor` lets new LLM output formats be added as one class without touching `CodeAgent`.
- **Aggregation (`o--`):** `PipelineAgent` composes ordered `Agent` stages; `ExtractorChain` tries `CodeExtractor`s in priority order.
- **Composition (`-->`):** `CodeAgent` owns its `LLMProvider`, `ExtractorChain`, and `SandboxController`; `OpenAICompatClient` delegates key rotation to `KeyPool`.

See also: [Project Structure](project-structure.md) · [System Architecture](architecture.md) · [Python Interfaces](interfaces.md)
