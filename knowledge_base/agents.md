# Agents

## Agents and tools

An agent combines a model, instructions, and tools. Tool calling lets a model request execution of a function with structured arguments. The application executes the function and returns its result. A runner manages the agent loop.

## Planning and reasoning loops

Agents use structured loops to break down complex tasks:
- **ReAct (Reason + Act):** The model alternates between reasoning about the current state, calling a tool, and observing the output.
- **Plan-and-Execute:** A planner drafts a multi-step roadmap first, and an executor carries out each step sequentially, replanning if an intermediate step fails.
- **Reflection:** The agent critiques its own intermediate output or tool results before finalizing a response.

Every loop should enforce stopping criteria—such as a maximum step count, token budget, or timeout—to prevent infinite retries.

## Memory and state management

- **Short-term memory:** The active conversation history and intermediate tool outputs stored within the context window.
- **Long-term memory:** Persistent user preferences, past summaries, or facts stored externally (e.g., in a database or vector store) and retrieved across sessions.
- **State management:** Explicit state objects track workflow variables, completed steps, and pending approvals independently of raw chat transcripts.

## Handoffs and orchestration

Handoffs delegate control to specialist agents. Orchestration coordinates steps, state, and routing. Tool failures should be handled explicitly, and agents should have bounded permissions.

Common orchestration patterns include:
- **Router / Triage:** A lightweight agent classifies intent and routes the request to a specialized sub-agent.
- **Sequential pipeline:** Agents pass structured outputs from one stage to the next (e.g., researcher -> writer -> reviewer).
- **Human-in-the-loop (HITL):** Execution pauses for explicit user confirmation before running irreversible or high-risk actions (e.g., deleting records, sending emails, or processing payments).
