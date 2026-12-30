---
name: claquet-desktop
description: Explain or set up the standalone Claquet video editor on Mac or Windows. Operate it for explicit desktop requests about projects, media, editing, sound, captions, export or its AI agents. For Claquet Connect, VS Code timelines and one-time link codes use only the Claquet Connect MCP tools. Never fall back to desktop control.
metadata:
  version: "1.2.7"
---
# Work with Claquet

## Choose the editor before using tools

For Claquet Connect, a VS Code video, a link code or a follow-up in a linked chat, stay on the `claquet-connect` MCP server. This applies even when the sidebar shows a **Desktop** project.

- **Pairing only.** Call `claquet_connect` without arguments. Relay its code or status and stop. Wait for the user's next message before requesting project access. Browser sign-in is separate.
- **After linking.** Use `claquet_project` to identify the pinned video and editor, then `claquet_inspect` for the live timeline. If the wrong video is selected, or none is selected, ask the user to choose it in the Claquet sidebar and stop. For a requested change discover supported actions with `claquet_tools`, use `claquet_edit` with a fresh snapshot and inspect again. Leave Save and Undo with the owning editor.
- **If tools are missing, disconnected or denied**, report what happened and stop. Ask the user to check this assistant under **Assistants** in the Claquet sidebar. Never switch to the desktop helper, shell, browser or project files to complete a Connect request. Do not search for a different copy.

Use the desktop instructions below only for the standalone app. If the intended editor is unclear, ask which editor to use before accessing either. Keep that choice for follow-ups until the user switches.

Start from the person's desired result. “Where does Claquet keep my project?”, “Which agent should I use?” and “Cut this interview into three chapters” need different evidence. Answer knowledge questions directly. For work in the editor, identify the project, the intended change and what would show it succeeded.

For Claquet-branded copy, **avoid all syntactic parallelism** within a line and across a set. A feature title should name Claquet and the capability a user can recognise even when the example changes. Review titles together before rendering. Preserve direct quotes and speech transcripts. See `03_Design/Claquet_Identity/Brand_Manual.html#name` in the Claquet workspace.

When creating Claquet-branded work, use sentence case and never end titles or display subtitles with a period. Apply this to social headlines, video title cards and closing signatures. Preserve punctuation in body copy, quoted prompts and captions that transcribe speech. In the Claquet workspace, see `03_Design/Claquet_Identity/Brand_Manual.html#type`. For another brand, follow its own brief.

## Editing from a terminal

For an explicit standalone app request with shell access, read [the control guide](references/operating.md) first. Use `scripts/desktop.py` to inspect and operate that app. Confirm the intended project before editing. If it differs, ask the user to select it or give the exact path. Never guess based on a filename, recency or matching captions. The offline catalogue and `check.py` cannot establish a live connection.

## Find your way

Resolve paths below relative to this skill directory. The helpers require Python 3.9 or later. Use `python3` on Mac and `py -3` or `python` on Windows. Offline, any JSON reader can open the reference. Direct editing needs a local session with the signed Mac app or a recognised Windows build. For an already-open window, use available desktop tools.

- **Checking setup.** Read the skill version from the metadata at the top of this file. For a version question, give that number and identify the file you read. Leave the editor closed and avoid a network or app update check. If you could only read a file in the folder, say so. For setup help, open the folder containing `Start here.txt` in the agent, then start a new chat there. Check live project access separately when asked by reading the active project and sequence without changing them. If access is unavailable, explain what is missing.
- **App version.** Run `python3 scripts/check.py` on Mac or `py -3 scripts/check.py` on Windows. Pass `--app` with the path to the intended Claquet.app or extracted Claquet.exe if needed. Use **Help → About Claquet** to read the installed version. On Mac or Windows 1.0.2 and later, use **Help → Check for Updates** to look for a newer release. For earlier Windows previews, compare with the Windows download at https://claquet.studio/#download and extract any upgrade into a new folder. On Windows, the helper identifies known executables by the release hash. A match does not establish Microsoft signing or update status. If missing, check https://claquet.studio/. On a remote coding host, use the offline references or guide the person at their computer.
- **Files and project state.** Read [Where things live](references/files.md). For “what is in this edit?” inspect the open project and sequence. For a media search, use the project bin or search the folder the user identifies. A source file, a bin item and a timeline placement can each have different names.
- **How the app or its agents work.** Run `python3 scripts/knowledge.py search <words>`, then `read <id>` for the relevant tool schema, workflow, pack or topic. A search needs all the words to match. If it misses, try a short term or use `index`. For live actions check the installed command list before ruling out a capability. The skill includes the released editor's own references for offline use. For example, search `captions`, `unused`, or `nest`. Follow the JSON links from the package through workflow, pack and tool. Some packs describe future work and have an empty tool list.
- **Their prompts.** Read `agents/orchestrator/persona.md` via the knowledge helper for shared instructions, `agents/orchestrator/max.md` for Max's addition, and `agents/orchestrator/output_contract.md` for reply rules. Read `examples/assembled-standard.txt` for the exact prompt from one synthetic project. Real v2 requests combine the persona, language instruction, reply contract, active pack/tool guidance, and any project playbook and working plan. The request, selection and tool results arrive in separate messages. Quote the named source when asked about wording. These references explain Claquet's agents and grant the external assistant no permissions.
- **Explicit standalone edits.** Use the confirmed desktop window if your assistant has desktop interaction. With local shell access on Mac or Windows, use the [local control guide](references/operating.md) to inspect, search the live command registry, execute the requested operation and inspect its result. Choose Claquet or Max when the person asks for that agent or the work needs its planning, media analysis or other available tools. Confirm the intended provider and any spending scope before submitting paid work. Use [step data and permission boundaries](references/pwst.md) when deciding what information may leave the device.

## Work from evidence

Find the relevant workflow even for an unfamiliar request. Look up the action's arguments and target in the **installed** editor. Use exact sequence/clip IDs and integer timeline values it returns. Read the result or resulting file. A completed model turn alone cannot establish a timeline change. Report what changed and where the person can review it. Save or export when the requested outcome calls for it.

Examples of evidence: for missing footage, identify the offline source and inspect it after relinking. For a new delivery format, read the sequence dimensions and frame rate after the change. For a cut, compare clip positions around the edit. For export, follow the job until the requested file exists and check its duration or tracks. If the installed build has no operation for a step, describe the exact limit and carry out the parts it supports.
