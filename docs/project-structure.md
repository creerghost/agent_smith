# Project Structure & Module Dependencies

## 1. Design Decisions Summary

| Area | Decision |
|---|---|
| **Sandbox Isolation** | Persistent subprocess worker (`worker.py`, **stdlib-only**) communicating via length-prefixed JSON over dedicated IPC pipes. |
| **SWE-bench Topology** | **Sandbox inside Docker**: the same stdlib-only `worker.py` runs inside the SWE-bench container (`--network none`, cgroup memory limit) via `docker exec -i`, sharing the exact same JSON IPC protocol as local mode. |
| **Package Layout** | `src/agent_smith/` core package + thin root entrypoints (`agent_mbpp.py`, `agent_swebench.py`, `mcp_tools_mbpp.py`, `mcp_tools_swebench.py`). |
| **LLM Client** | Custom `httpx` OpenAI-compatible client behind an `LLMProvider` Protocol, with multi-key `KeyPool` rotation/cooldown and optional provider fallback. |
| **Agent Extensibility** | `Agent` Protocol with single `CodeAgent` as default and composable `PipelineAgent` for multi-agent pipelines. |
| **Sandbox Security** | 4-layer stdlib defense-in-depth: AST pre-check + restricted builtins/guarded `__import__`/`open` + irreversible `sys.addaudithook` + `RLIMIT_AS` & parent `SIGKILL` watchdog (+ Docker namespaces for SWE-bench). |
| **Timeout Semantics** | Parent watchdog kills runaway sandbox code with `SIGKILL` and **pauses** the timer while an MCP tool call is in flight. |
| **Code Extraction** | Ordered `ExtractorChain` (Python fenced block primary + XML `<invoke>`, Hermes JSON `<tool_call>`, and ReAct transpilers) with explicit feedback on missing/malformed blocks. |
| **Token Budgets** | Output truncation (head+tail with explicit notice), observation compaction for older steps, and pre-call budget guards. |
| **SWE-bench Search Tools** | Zero-install container tools (`git grep` + Python `ast` script with regex fallback). |

---

## 2. Repository Layout

```text
agent_smith/
├── .env.example                 # Template for free-tier API keys (no real secrets)
├── .gitignore                   # Ignores docs/agent_smith.pdf, .env, .venv/, evaluations/
├── .python-version              # 3.10
├── pyproject.toml               # uv + hatchling config, deps, ruff/mypy/pytest settings
├── README.md                    # 42-format documentation (architecture, loop, sandbox, benchmarks)
├── BENCHMARK_REPORT.md          # 5+ models x 3+ SWE-bench tasks + ablation study
│
├── agent_mbpp.py                # Thin root entrypoint: uv run python -m agent_mbpp
├── agent_swebench.py            # Thin root entrypoint: uv run python -m agent_swebench
├── mcp_tools_mbpp.py            # Thin root MCP server (stdio / Streamable HTTP) for MBPP
├── mcp_tools_swebench.py        # Thin root MCP server (stdio / Streamable HTTP) for SWE-bench
│
├── configs/
│   ├── sandbox_template.json    # Default SandboxConfig JSON
│   └── models.json              # Free-tier provider endpoints & model definitions
│
├── docs/
│   ├── agent_smith.pdf          # Subject specification (gitignored)
│   ├── project-structure.md     # Repository layout & module dependency graph
│   ├── architecture.md          # System architecture & execution pipeline
│   ├── uml.md                   # UML class diagram & design seams
│   └── interfaces.md            # Core Python 3.10 Protocol & dataclass interfaces
│
├── src/
│   └── agent_smith/
│       ├── __init__.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── sandbox.py       # SandboxConfig
│       │   ├── tasks.py         # MBPPTaskInput, SWEBenchTaskInput
│       │   └── output.py        # StepMetrics, SolutionOutput
│       ├── sandbox/
│       │   ├── __init__.py
│       │   ├── interfaces.py    # WorkerLauncher, WorkerHandle, ExecutionResult
│       │   ├── ipc.py           # Length-prefixed JSON framing over pipes/stdio
│       │   ├── worker.py        # Stdlib-only isolated runner (AST, builtins, audit hook, RLIMIT_AS)
│       │   ├── launcher.py      # LocalSubprocessLauncher, DockerWorkerLauncher
│       │   ├── controller.py    # SandboxController (watchdog, MCP proxy, manual builder)
│       │   └── cli.py           # Interactive REPL: uv run sandbox
│       ├── mcp/
│       │   ├── __init__.py
│       │   ├── interfaces.py    # MCPClient, ToolSchema, ResourceSchema, PromptSchema
│       │   ├── client.py        # MCPClientAdapter (stdio & Streamable HTTP)
│       │   └── servers/
│       │       ├── __init__.py
│       │       ├── mbpp.py      # run_tests + helper tools
│       │       └── swebench.py  # All 9 mandatory SWE-bench tools
│       ├── docker/
│       │   ├── __init__.py
│       │   ├── interfaces.py    # ContainerRuntime, ExecResult
│       │   └── manager.py       # ContainerManager (docker run/cp/exec/cleanup)
│       ├── llm/
│       │   ├── __init__.py
│       │   ├── interfaces.py    # LLMProvider, LLMResponse, KeyPool
│       │   ├── key_pool.py      # Multi-key rotation & rate-limit cooldown
│       │   └── client.py        # OpenAICompatClient (httpx)
│       ├── extraction/
│       │   ├── __init__.py
│       │   ├── interfaces.py    # CodeExtractor, ExtractionResult
│       │   ├── chain.py         # ExtractorChain
│       │   └── parsers.py       # PythonBlock, XmlTool, JsonTool, ReAct extractors
│       ├── prompts/
│       │   ├── __init__.py
│       │   ├── manual.py        # Dynamic MCP tool & final_answer manual builder
│       │   ├── mbpp.py          # MBPP system & task prompts
│       │   └── swebench.py      # SWE-bench system & task prompts
│       └── core/
│           ├── __init__.py
│           ├── interfaces.py    # Agent Protocol, AgentState, ExecutionLimits
│           ├── budget.py        # Token/iteration/time guard + observation compactor
│           ├── code_agent.py    # Single CodeAgent (Thought -> Code -> Observation)
│           ├── pipeline.py      # PipelineAgent (multi-agent extensibility)
│           └── runners.py       # CLI composition roots for MBPP and SWE-bench
│
└── tests/
    ├── test_imports.py
    ├── test_schemas.py
    ├── test_sandbox_security.py # All 7 exam_sandbox.sh security & MCP checks
    ├── test_extraction.py
    ├── test_llm_client.py
    ├── test_mbpp_tools.py
    └── test_swebench_tools.py
```

---

## 3. Module Dependency Graph

Acyclic layering — `sandbox/worker.py` has **zero** third-party imports so it executes identically on host Python 3.10 and inside SWE-bench Docker containers.

```mermaid
flowchart TD
    subgraph Root["Thin Root Entrypoints"]
        R_MBPP["agent_mbpp.py"]
        R_SWE["agent_swebench.py"]
        R_MCP_M["mcp_tools_mbpp.py"]
        R_MCP_S["mcp_tools_swebench.py"]
    end

    subgraph Pkg["src/agent_smith/"]
        CLI["sandbox/cli.py (uv run sandbox)"]
        CORE["core/ (Agent, CodeAgent, PipelineAgent, Budget)"]
        PROMPTS["prompts/ (System prompts, manual builder)"]
        EXT["extraction/ (ExtractorChain: Py, XML, JSON, ReAct)"]
        LLM["llm/ (LLMProvider, OpenAICompatClient, KeyPool)"]
        SBX["sandbox/ (SandboxController, WorkerLauncher, IPC)"]
        WRK["sandbox/worker.py (stdlib-only isolated runner)"]
        MCPC["mcp/ (MCPClientAdapter: stdio & streamable HTTP)"]
        MCPS["mcp/servers/ (MBPP & SWE-bench tool impls)"]
        DOCK["docker/ (ContainerManager: run, exec, cp, cleanup)"]
        SCH["schemas/ (Pydantic: SandboxConfig, TaskInput, SolutionOutput)"]
    end

    R_MBPP --> CORE
    R_SWE --> CORE
    R_SWE --> DOCK
    R_MCP_M --> MCPS
    R_MCP_S --> MCPS
    CLI --> SBX

    CORE --> LLM
    CORE --> EXT
    CORE --> SBX
    CORE --> PROMPTS
    CORE --> SCH

    SBX --> MCPC
    SBX --> WRK
    SBX --> DOCK
    SBX --> SCH

    MCPS --> DOCK
    MCPS --> SCH
    LLM --> SCH
    PROMPTS --> SCH
```

See also: [System Architecture](architecture.md) · [UML Class Diagram](uml.md) · [Python Interfaces](interfaces.md)
