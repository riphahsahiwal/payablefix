# Documentation change summary

**Project:** AP Invoice Exception Agent  
**Source:** The 12 Markdown files supplied in `files.zip`  
**Purpose:** Add an executable handoff for a coding agent to set up project-local Agent Skills, development MCP servers and the local development toolchain.

## New file

- `AGENT_BOOTSTRAP.md` — the single instruction file to give to the coding agent. It covers repository inspection, safe installation, current skills/repositories, MCP configuration, local toolchain setup, scaffolding, verification, documentation updates, agent-role ownership and the final setup report.

## Existing files updated

| File | Changes |
|---|---|
| `README.md` | Added a first-time coding-agent bootstrap note and link in the documentation table. |
| `AGENTS.md` | Added bootstrap-first instruction, skills to load by task, clarified developer MCP versus product MCP, restored schema-tool/GitHub usage guidance and added the bootstrap link. |
| `SETUP.md` | Added project-local skill installation commands, Superpowers host-specific installation guidance, developer MCP setup, a credential-free config template and verification checklist. |
| `ARCHITECTURE.md` | Added a section distinguishing developer MCP servers from the product's read-only, tenant-scoped `ap-agent-mcp`. |
| `PLAN.md` | Added agent-toolchain installation and verification tasks to Phase 0/M0. Tasks remain marked TODO because no installation was performed during document preparation. |
| `MEMORY.md` | Recorded the recommended agent tooling baseline as pending installation and added MCP credential/scope gotchas. |

## Existing files preserved unchanged

`PRD.md`, `DATABASE.md`, `DESIGN.md`, `API.md`, `RULES.md` and `TESTING.md` were not changed. Their existing product scope, schema, UI, API, engineering and testing requirements remain intact.

## Removal policy

No product feature, non-goal, acceptance criterion, security control, test gate, milestone or existing architectural decision was intentionally removed. Several MCP descriptions were clarified and consolidated so developer tools cannot be confused with the product's own MCP server.

## Important status note

These are documentation and setup instructions. No skills, runtimes, MCP servers, databases, cloud projects or application dependencies were installed by preparing this package. The coding agent must verify every installation and report PASS, FAIL, BLOCKED or NOT IMPLEMENTED rather than assuming success.
