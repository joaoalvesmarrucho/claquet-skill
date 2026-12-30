# Claquet Desktop skill

Use this skill to control the standalone [Claquet video editor](https://claquet.studio/) on Mac or Windows from a coding assistant. Ask it to inspect a timeline, change captions or prepare an export.

**Editing inside VS Code?** Install [Claquet Connect](https://marketplace.visualstudio.com/items?itemName=claquet-studio.claquet) from Extensions. You can skip the desktop skill. Choose the video in the Claquet sidebar, then connect your assistant under **Assistants**. Enter the one-time code in the sidebar and return to the same assistant chat for edits.

## Install for desktop editing

[Download the skill workspace (1.2.8)](https://storage.googleapis.com/claquet-downloads/skills/claquet-agent-1.2.8.zip), unzip it and open the Claquet folder in your assistant. You can also install the skill in an existing project.

```sh
npx skills add joaoalvesmarrucho/claquet-skill
```

Open your project in the standalone app and try asking “Which video is open in Claquet Desktop? Leave the timeline unchanged.”

Version 1.2.8 recognizes the Windows 1.0.8 preview and documents visual search, image previews and the permissions menu in chat. Windows may block the unsigned preview.

If you use both editors, the skill directs your assistant to stay with the video linked through Connect for VS Code requests. If the connection fails, the instructions tell the assistant to stop and ask you to check the link.
