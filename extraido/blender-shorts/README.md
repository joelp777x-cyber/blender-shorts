# blender-shorts: a free Claude skill for cartoon Shorts

This is a skill for Claude Code. It makes a vertical cartoon Short from your story, two ways:

- without Blender: under half a minute for a 9-second Short
- with Blender's light: about an hour for a 9-second Short

You only answer a few questions. Claude sets up every tool it needs by itself.

## Install

1. Unzip this folder.
2. Open the Claude app on your computer and go to the Code tab.
3. Ask it: "Put the blender-shorts skill from my Downloads in my skills folder."

   Or move the `blender-shorts` folder yourself into the skills folder:
   - Mac and Linux: `~/.claude/skills/` (the `.claude` folder in your home folder is hidden; in Finder press Cmd+Shift+. to see it)
   - Windows: `C:\Users\<your name>\.claude\skills\`

## Use

Tell Claude your story, for example:
"Make me a cartoon Short: a guy opens his pizza box, and it's empty."

It asks a few questions (what happens, where, how long, with or without Blender), then makes the video.
The first time, it downloads what it needs (Blender, a hidden browser and, for some looks, free 3D assets), so the first Short takes longer.

## Good to know

- Made and tested on a Mac (Apple M5, 24 GB). Windows and Linux are not tested yet.
- The 3D textures and models it downloads are from Poly Haven (CC0, free to use).
- Ask for one test picture first before a full Blender render: one picture takes about 13 seconds, the full video about an hour.
