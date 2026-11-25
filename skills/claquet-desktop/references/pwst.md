# Step facts

This operator skill drives the Claquet editor package. A user's job selects a workflow. Its capability packs point to tool definitions. The packaged catalogue is read-only evidence. The installed editor, account and native permission dialogs enforce what can actually run. Use the runtime command registry for direct edits and the active in-app tool schema for delegated work.

Catalogue app: Claquet. Engines: the external coding assistant and native Claquet. Static native source commit: see `references/editor.json`. Operator version: 1.0.0. Source inspection date: 2026-11-25. Each row below describes the named step at that version. The external assistant's own model route and retention apply to anything returned to its conversation. If unknown, classify that planner step conservatively.

| Step | data_access | egress | memory_write | side_effect | confirmation | Proof or limit |
| --- | --- | --- | --- | --- | --- | --- |
| Read reference | app_data | device | none | read_only | none | knowledge.py reads only the bundled snapshot. |
| Check installation | app_data | device | none | read_only | none | check.py inspects bundle metadata. |
| Check release | none | app_server | none | read_only | none | Fixed public appcast URL receives no project or installed version. |
| Start control | app_data | device | app_memory | writes | none | desktop.py creates a private temporary session. Launching an optional named project also reads workspace_files. |
| Inspect project, registry or reply | user_content | device | none | read_only | none | Native inspect, command list and chat state on the authenticated loopback session. |
| Direct native command | unknown | external_or_unknown | unknown | unknown | none | Look up the exact action and parameters. An undoable edit writes project state. Export writes workspace files. System or external actions have their own effects and confirmations. Registry availability alone proves no narrower facts. |
| Draft | user_content | device | app_memory | writes | none | Native composer and project chat draft. |
| Open setup or choose mode | app_data | device | app_memory | writes | none | Visible native settings and service picker. Persistent permission choices belong to the person. |
| Connect BYOK | app_data | named_provider | none | writes | user_confirms | User enters a session-memory key and connects in Claquet. Provider model discovery contacts the chosen provider. |
| Submit managed prompt | user_content | app_server | app_memory | unknown | none | Native Send starts the managed turn with existing account, permission and billing rules. Its onward planner call uses the managed provider; tool effects depend on the turn. |
| Submit BYOK prompt | user_content | named_provider | app_memory | unknown | none | Native provider and model picker chooses the route. Provider retention depends on that service. |
| Forget session | app_data | device | none | irreversible | none | Removes only this helper's local credential file. |
| External assistant planner | unknown | external_or_unknown | unknown | unknown | none | The host assistant's configuration supplies route proof. A local editor socket establishes only the socket's destination. |

Read `tools/<name>.json` through the knowledge helper for Claquet's native schema and tool guidance. The factory's five facts and native `egressClass` describe different properties. Record an unproven property as unknown. Read the [Factory PWST language](https://github.com/joaoalvesmarrucho/orus-factory/blob/0ebe62342638aa46d0abda40d01997938bd3833f/pwst/language.md) for the definitions.
