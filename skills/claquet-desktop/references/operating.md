# Operate the editor

## An already-open window

Use the assistant's existing desktop tools with the visible Claquet window. Confirm its project and selection, then use menus, panels, the timeline or the AI composer as appropriate. If the host cannot see or operate this Mac, give the user the specific native action or a paste-ready prompt and distinguish guidance from execution.

## A local shell

The helpers use Python's standard library and macOS utilities. From the skill folder run `python3 scripts/desktop.py start`, optionally with `--app "/path/to/Claquet.app"` and/or `--project "/path/to/Film.clqt"`. It launches the signed app with its ordinary input and recovery controls. An already-running app started from Finder has no listener by default. Use its window or let the user save and quit before starting a controlled session. Never force a restart.

The output gives a private session **directory**. In the examples, replace `/path/from/start` with that path. The helper checks which process owns the loopback listener and reads its temporary credential internally. Keep the session file private. Multiple shell invocations on this Mac can reuse the directory.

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

Use `mode claquet`, `mode max` or `mode byok` with the same session argument, or use the service picker in the sidebar. Read its visible result. A disabled option, sign-in page or permission dialog is an intermediate state. For account pairing, the user signs in via the browser and checks the matching code. For Max, let the person decide the remembered full-access permission and any separate terminal grant in the native dialog.

For requested BYOK setup, `keys` opens Settings → API keys. Check the account's entitlement in the app. The user selects the provider, enters their key in the native masked field and clicks Connect. They can then select a model from the provider's returned list. Connecting checks the provider; model use is billed by that provider. Keys stay in app memory until disconnect or quit. Never request a key through chat, shell arguments, environment dumps, screenshots or clipboard reads. Setup is complete when the connected provider and available model are visible. Sending a test message is a separate paid action.

Draft through the visible composer or pipe plain prompt text on stdin to `draft`:

```sh
printf '%s\n' 'Find unused photos in the active sequence and list their names.' | python3 scripts/desktop.py --session "/path/from/start" draft
python3 scripts/desktop.py --session "/path/from/start" status
```

For a requested submission, check the visible draft, attachments, selected mode/model and project, then use `send` once or click Send. A shell-only session can leave the draft for the user to review and send. Poll `status` for the latest request ID, pending state, reply and outcome. Match it to this submission; another conversation can have its own last reply. Read the timeline or output independently. On timeout or a dropped connection inspect the existing turn or use the sidebar's GET-only history refresh. Never resend a paid prompt merely because its reply was delayed.

For complex requests, give the native agent the desired output, source project or selection, constraints and success criteria. It can discover installed commands via `listCommands`, follow detail and paging queries, and use `lookup` on actual media, sequences and its retained history. Max can discover additional native actions via `maxEditorCommand` when offered. The installed app and the selected account determine runtime availability.
