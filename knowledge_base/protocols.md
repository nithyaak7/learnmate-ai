# Protocols

## MCP

Model Context Protocol (MCP) standardizes how applications connect to external tools, resources, and prompts. A host coordinates clients that connect to servers. Permissions and validation remain necessary.

### MCP primitives and architecture

- **Tools:** Model-controlled functions that perform actions or computations (e.g., querying a database, creating a ticket).
- **Resources:** Application-controlled, read-only data sources exposed via URIs (e.g., files, logs, database schemas) that provide context.
- **Prompts:** User-controlled, reusable prompt templates exposed by a server for common workflows.
- **Transports:** MCP supports local communication over `stdio` as well as remote communication over HTTP (Streamable HTTP / SSE).

## A2A

Agent-to-agent (A2A) protocols support communication between independent agents. Agent discovery and task exchange enable delegation across systems. MCP focuses on access to capabilities and context, whereas A2A focuses on agent collaboration.

### A2A concepts

- **Agent Card:** A standardized metadata document (typically JSON) advertising an agent's identity, endpoint, authentication requirements, and supported skills for discovery.
- **Task lifecycle:** Work is exchanged as stateful tasks that transition through statuses such as submitted, working, input-required, completed, or failed.
- **Artifacts and messages:** Agents exchange structured messages during execution and return final outputs as typed artifacts, supporting both synchronous and long-running asynchronous workflows.

## Security and interoperability

- **Authentication and authorization:** Remote MCP servers and A2A endpoints should enforce standard auth (e.g., OAuth 2.0, scoped API tokens) rather than relying on implicit trust.
- **Using MCP and A2A together:** A multi-agent system can use A2A to coordinate high-level delegation between specialist agents while each individual agent uses MCP to access its own local tools and data sources.
