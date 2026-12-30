# Operate the editor

## Standalone app only

For a one-time link code, a VS Code timeline or a Claquet Connect session, follow [Choose the editor](../SKILL.md#choose-the-editor-before-using-tools). Stop here even if the MCP tools are missing. These helpers start a separate desktop session and cannot read unsaved VS Code changes.

For an explicit standalone request, use only the project the user identified. If the open project differs, ask them to select the right one. Never open a second writer on a file still being edited in VS Code.

Use the paths below from the skill folder. If your working directory is the project, prefix each script path with the installed skill directory, for example `.agents/skills/claquet-desktop/`. Start with `check.py` without `--app`. On Windows it checks common install locations and extracted builds on the Desktop and in Downloads. `--app .` restricts the check to the working folder.

Reuse the session ID returned by your own previous `desktop.py start` if available. If commands run in separate terminals, pass the returned ID to each call. If the terminal loses output, confirm the session and inspect the project before repeating an edit. A running process alone gives no information about account permissions or an existing session.

## An already-open window

Use the assistant's existing desktop tools with the visible Claquet window. Confirm its project and selection, then use menus, panels, the timeline or the AI composer as appropriate. If the host cannot see or operate the editor, give the user the specific native action or a paste-ready prompt and distinguish guidance from execution.

## A local shell on Mac or Windows

Run the helper from this skill’s folder. A normal launch from Finder or Explorer has no control session. Use the existing window if possible or let the user save and quit before starting a controlled session. Never force a restart. Add `--project` with the path to a .clqt or .fcproj file to open that edit at launch.

On Windows, extract the app ZIP first. Use PowerShell and Python 3.9 or later. If `py` is missing, use `python` with Python 3. Use UTF-8 for piped JSON and text.

```powershell
py -3 scripts/check.py
$session = (py -3 scripts/desktop.py start | ConvertFrom-Json).session
if (!$session) { throw 'Check the start result before continuing.' }
py -3 scripts/desktop.py --session $session inspect project
py -3 scripts/desktop.py --session $session inspect sequence
py -3 scripts/desktop.py --session $session commands "marker"
```

For a portable copy outside the usual folders or multiple installations, pass `--app "C:\path\to\Claquet.exe"` to both `check.py` and `desktop.py start`. The client checks the executable against the release hashes bundled with the skill. For an unknown build, check the app and skill versions before retrying. Never skip verification. The returned session ID names an entry in Windows Credential Manager for this sign-in. Use the same ID and sign-in for subsequent commands.

To edit an existing project use `desktop.py start --project "path-to-saved-project.clqt"` in place of the bare start above. Inspect the bin and sequence before editing. Tools such as `placeClips` belong to the in-app agent. For direct control, search the live `commands` registry for the operation you need, for example `timeline.place` for a bin item in an existing sequence. Check its availability, parameters and target, then inspect the resulting timeline.

On Mac, run `python3 scripts/desktop.py start`, optionally with `--app "/path/to/Claquet.app"`. The helper checks the signature and returns a private session directory. Keep it private.

The remaining examples use Mac shell syntax. On Windows, substitute `py -3` and the session ID above. Both clients check the connection owner before sending requests. Keep the credential inside the helper.

```sh
python3 scripts/desktop.py --session "/path/from/start" inspect project
python3 scripts/desktop.py --session "/path/from/start" inspect sequence
python3 scripts/desktop.py --session "/path/from/start" commands "marker"
```

Search any editing intent or command family; use `--offset 30` to page. The response includes command IDs, parameters, availability and a target value for the current project, revision, sequence, selection and playhead. For an authorized edit, use an enabled command and its declared parameters. For example, after finding `markers.add`:

```sh
printf '%s\n' '{"name":"Opening"}' | python3 scripts/desktop.py --session "/path/from/start" run markers.add --target "value-from-commands"
python3 scripts/desktop.py --session "/path/from/start" inspect sequence
```

Check the marker's position and name. Some actions open a native dialog or start a job. Inspect the dialog, job or output before declaring success. A target change requires fresh discovery. After an ambiguous socket error, read back the state before considering another edit. A command can have effects outside Undo, such as replacing a file. Use native save/replace dialogs and the user's requested destination. When done, run `forget` with the same session argument to remove the local credential. Quitting Claquet normally closes its listener.

## Claquet, Max and BYOK

Use `mode claquet`, `mode max` or `mode byok` with the same session argument, or use the service picker in the sidebar. Read its visible result. A disabled option, sign-in page or permission dialog is an intermediate state. For account pairing, the user signs in via the browser and checks the matching code. The person chooses permissions from the menu next to **+** in the chat footer. The choice applies to this account on this computer.

In Claquet 1.0.8, **Ask for approval** asks once per request for web research and separately for computer searches. **Approve for me** is the default and allows both automatically. Both modes ask before opening another app or running each terminal command where supported. **Full access** allows these actions automatically. Respect a refusal and leave the permission mode unchanged. If web research is declined, do not search the computer for substitutes.

For a visual review, ask the native agent to show the references in the conversation before editing. When available, `showMedia` presents up to eight project items or search previews. A question can attach up to two previews to each choice. Wait for the person's answer. Displaying a thumbnail alone does not analyse the image, verify its reuse terms or import it.

For requested BYOK setup, `keys` opens Settings → API keys. Check the account's entitlement in the app. The user selects the provider, enters their key in the native masked field and clicks Connect. They can then select a model from the provider's returned list. Connecting checks the provider; model use is billed by that provider. Keys stay in app memory until disconnect or quit. Never request a key through chat, shell arguments, environment dumps, screenshots or clipboard reads. Setup is complete when the connected provider and available model are visible. Sending a test message is a separate paid action.

Draft through the visible composer or pipe plain prompt text on stdin to `draft`:

```sh
printf '%s\n' 'Find unused photos in the active sequence and list their names.' | python3 scripts/desktop.py --session "/path/from/start" draft
python3 scripts/desktop.py --session "/path/from/start" status
```

For a requested submission, check the visible draft, attachments, selected mode/model and project, then use `send` once or click Send. A shell-only session can leave the draft for the user to review and send. Poll `status` for the latest request ID, pending state, reply and outcome. Match it to this submission; another conversation can have its own last reply. Read the timeline or output independently. On timeout or a dropped connection inspect the existing turn or use the sidebar's GET-only history refresh. Never resend a paid prompt merely because its reply was delayed.

For complex requests, give the native agent the desired output, source project or selection, constraints and success criteria. It can discover installed commands via `listCommands`, follow detail and paging queries, and use `lookup` on actual media, sequences and its retained history. Max can discover additional native actions via `maxEditorCommand` when offered. The installed app and the selected account determine runtime availability.
