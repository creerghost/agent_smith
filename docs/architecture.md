# System Architecture & Execution Pipeline

## 1. System Architecture & Security Boundaries

The host process owns the orchestration loop, LLM client, MCP client, and watchdog. Untrusted LLM-generated Python code executes in an isolated stdlib-only `worker.py` process:
- **Local mode (`exam_sandbox.sh` & MBPP)**: `LocalSubprocessLauncher` runs `worker.py` in a dedicated OS subprocess with 4-layer stdlib security.
- **Docker mode (SWE-bench)**: `DockerWorkerLauncher` runs the exact same `worker.py` inside the SWE-bench container (`--network none`, cgroup memory limit) over `docker exec -i` using the same length-prefixed JSON IPC protocol.

```mermaid
flowchart LR
    subgraph Host["Host Process (Python 3.10 / uv)"]
        ORCH["Agent Orchestrator (CodeAgent / PipelineAgent)"]
        LLM_C["LLMClient + KeyPool"]
        EXT_C["ExtractorChain"]
        SBX_C["SandboxController (Watchdog + IPC + MCP Client)"]
        MCP_S["MCP Server (mcp_tools_mbpp.py / mcp_tools_swebench.py)"]
    end

    API["Free-Tier LLM APIs (OpenRouter / Groq / Gemini / Mistral)"]

    subgraph LocalIso["Local Sandbox Mode (exam_sandbox.sh & MBPP)"]
        W_LOC["Subprocess worker.py (AST + Builtins + addaudithook + RLIMIT_AS)"]
    end

    subgraph DockerIso["SWE-bench Docker Container (--network none, cgroup RAM)"]
        W_DOC["docker exec worker.py (AST + Builtins + addaudithook + RLIMIT_AS)"]
        REPO["/testbed Repository & Conda Env"]
    end

    ORCH -->|"Prompt + history"| LLM_C
    LLM_C <-->|"HTTPS /chat/completions"| API
    ORCH -->|"Raw LLM text"| EXT_C
    EXT_C -->|"Python code + warnings"| ORCH
    ORCH -->|"execute(code)"| SBX_C

    SBX_C <-->|"Length-prefixed JSON pipes"| W_LOC
    SBX_C <-->|"Length-prefixed JSON via docker exec -i"| W_DOC

    SBX_C <-->|"MCP (stdio or Streamable HTTP)"| MCP_S
    MCP_S -->|"docker exec (read/edit/grep/ast/pytest/git diff)"| REPO
```

---

## 2. Execution Pipeline (`Thought → Code → Observation`)

```mermaid
sequenceDiagram
    participant Agent as CodeAgent
    participant Budget as Budget & Compactor
    participant LLM as LLMClient + KeyPool
    participant Ext as ExtractorChain
    participant Sbx as SandboxController
    participant Wrk as Worker (Local / Docker)
    participant MCP as MCP Server

    Agent->>Budget: Check iteration, time, token limits & compact old observations
    Agent->>LLM: generate(messages, stop_sequences)
    LLM-->>Agent: raw_text, usage, latency_ms, retries

    Agent->>Ext: extract(raw_text)
    alt No valid code block
        Ext-->>Agent: ExtractionResult(code="", warning="No code block found")
        Note over Agent: Feed explicit warning back as Observation
    else Code extracted (with optional malformed-block note)
        Ext-->>Agent: ExtractionResult(code, warnings)
        Agent->>Sbx: execute(code)
        Sbx->>Wrk: JSON execute(code) + start watchdog timer
        opt Sandboxed code calls an MCP tool
            Wrk->>Sbx: JSON tool_call(name, kwargs)
            Note over Sbx: Pause sandbox timeout watchdog
            Sbx->>MCP: call_tool(name, kwargs)
            MCP-->>Sbx: tool_output (truncated with notice if oversized)
            Note over Sbx: Resume sandbox timeout watchdog
            Sbx->>Wrk: JSON tool_result(output)
        end
        alt final_answer(value) called
            Wrk-->>Sbx: JSON final_answer(value)
            Sbx-->>Agent: ExecutionResult(is_final=True, final_answer=value)
            Note over Agent: Stop loop & emit SolutionOutput JSON
        else Normal completion or error/timeout
            Wrk-->>Sbx: JSON result(stdout, stderr, error)
            Sbx-->>Agent: ExecutionResult(output, timed_out)
            Note over Agent: Record StepMetrics & loop
        end
    end
```

See also: [Project Structure](project-structure.md) · [UML Class Diagram](uml.md) · [Python Interfaces](interfaces.md)
