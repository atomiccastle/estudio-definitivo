# Estudio Definitivo

[Español](README.es.md) · **English**

A Claude skill for making 3D Shorts and reels that show **how a device works on the inside**. It covers the whole process: topic, script, voice, Blender scene, sound, thumbnail, title, description and publishing.

The skill's instructions are written in Spanish. Claude reads them without trouble, and you can talk to it in English.

## Install

```
git clone https://github.com/atomiccastle/estudio-definitivo.git ~/.claude/skills/estudio-definitivo
```

Then start a new Claude Code conversation and ask, for example: "Give me 5 topics for a video" or "Write the script for how a clothes iron works". The programs needed for the 3D work are listed in [referencias/instalar.md](referencias/instalar.md).

## What's inside

| Folder | What it is |
|---|---|
| [SKILL.md](SKILL.md) | The whole process, step by step |
| [referencias/](referencias) | Topics, script, video rules, voice and sound, titles and copy, publishing, research and measuring |
| [codigo/biblioteca/](codigo/biblioteca) | Ready-made 3D parts for Blender, with a [catalog](codigo/biblioteca/CATALOGO.md) |
| [codigo/plantilla-blender/](codigo/plantilla-blender) | The starting point for a new video |
| [codigo/ejemplo-video/](codigo/ejemplo-video) | The code of a published video |
| [codigo/vista-previa/](codigo/vista-previa) | Watch the draft and leave notes on the frame |
| [codigo/youtube/](codigo/youtube) | Research topics on YouTube and measure your videos on YouTube, Facebook, Instagram and TikTok |

It does not include voices, music, keys or the channel's logo: everyone brings their own.

[MIT](LICENSE) license: you can use and modify it as long as you keep the credit. Work by other authors is listed in [CREDITOS.md](CREDITOS.md) with its own license.
