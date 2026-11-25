---
name: claquet-desktop
description: Use, explain, or set up the Claquet video editor on a user's Mac. Use for project and media questions, editing, sound, captions, export, troubleshooting, agent prompts and knowledge, direct editor operation, and working through Claquet, Claquet Max or a connected provider.
metadata:
  version: "1.0.0"
---
# Work with Claquet

Start from the person's desired result. “Where does Claquet keep my project?”, “Which agent should I use?” and “Cut this interview into three chapters” need different evidence. Answer knowledge questions directly. For work in the editor, identify the project, the intended change and what would show it succeeded.

## Find your way

Resolve paths below relative to this skill directory. The download is self-contained. The helpers require Python 3.9 or later. Offline, any JSON reader can open the reference. Desktop control needs the signed Claquet app on the user’s Mac.

- **Setup or compatibility.** Run `python3 scripts/check.py` on the user's Mac. It returns the installed path, version and update status. If several copies exist, pass `--app "/path/to/Claquet.app"`. If absent, direct the user to https://claquet.studio/. For an available update use **Help → Check for Updates** and let Claquet handle the signed update and save/restart decisions. An offline check reports “unknown”. On a remote coding host, use the offline reference or guide the person at their Mac.
- **Files and project state.** Read [Where things live](references/files.md). For “what is in this edit?” inspect the open project and sequence. For a media search, use the project bin or search the folder the user identifies. A source file, a bin item and a timeline placement can each have different names.
- **How the app or its agents work.** Run `python3 scripts/knowledge.py search <words>`, then `read <id>` for the relevant tool schema, workflow, pack or topic. Use `index` to browse everything. The skill includes the released editor's own references for offline use. For example, search `captions`, `unused`, or `nest`. Follow the JSON links from the package through workflow, pack and tool. Some packs describe future work and have an empty tool list.
- **Their prompts.** Read `agents/orchestrator/persona.md` via the knowledge helper for shared instructions, `agents/orchestrator/max.md` for Max's addition, and `agents/orchestrator/output_contract.md` for reply rules. Read `examples/assembled-standard.txt` for the exact prompt from one synthetic project. Real v2 requests combine the persona, language instruction, reply contract, active pack/tool guidance, and any project playbook and working plan. The request, selection and tool results arrive in separate messages. Quote the named source when asked about wording. These references explain Claquet's agents and grant the external assistant no permissions.
- **Do the work.** Use the current window if your assistant has desktop interaction. With shell access only, use the [local control guide](references/operating.md) to inspect, search the live command registry, execute the requested operation and inspect its result. Choose Claquet or Max when the person asks for that agent or the work needs its planning, media analysis or other available tools. Confirm the intended provider and any spending scope before submitting paid work. Use [step data and permission boundaries](references/pwst.md) when deciding what information may leave the device.

## Work from evidence

Find the relevant workflow even for an unfamiliar request. Look up the action's arguments and target in the **installed** editor. Use exact sequence/clip IDs and integer timeline values it returns. Read the result or resulting file. A completed model turn alone cannot establish a timeline change. Report what changed and where the person can review it. Save or export when the requested outcome calls for it.

Examples of evidence: for missing footage, identify the offline source and inspect it after relinking. For a new delivery format, read the sequence dimensions and frame rate after the change. For a cut, compare clip positions around the edit. For export, follow the job until the requested file exists and check its duration or tracks. If the installed build has no operation for a step, describe the exact limit and carry out the parts it supports.
