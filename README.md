# Skill Arsenal

A Claude plugin marketplace that installs 180+ skills, in 11 packs, **directly from the GitHub repositories of the people who made them**. This repo holds no copies of their skills: each pack points at its maker's repo, so when they ship an update you get it.

## Install

**Claude app (claude.ai, desktop, Cowork):** Plugins → Add → Add marketplace → enter `sahil-bagaria/skill-arsenal`, then add the packs you want. On the marketplace, turn on **Sync automatically**.

**Claude Code (terminal and VS Code extension):**

```
/plugin marketplace add sahil-bagaria/skill-arsenal
/plugin install arsenal-gstack@skill-arsenal
```

Then open `/plugin` → **Marketplaces** → `skill-arsenal` → turn on **auto-update**.

## How updates flow

A GitHub Action (`.github/workflows/refresh-marketplace.yml`) runs every 6 hours. It checks each maker's repo, pins the newest commit, and adds or removes skills they added or deleted (hand-picked packs keep their selection). When anything changed it commits to this repo, and that commit is what tells the Claude app and Claude Code to pull the update. Run it now from **Actions → Refresh marketplace from upstream → Run workflow**.

To keep a pack hand-picked instead of mirroring everything its maker ships, add its name to `CURATED` in `scripts/refresh_marketplace.py`.

## Packs

| Pack | Skills | Source (original maker) | Maker | License |
|---|---|---|---|---|
| `arsenal-gstack` | 68 | [garrytan/gstack](https://github.com/garrytan/gstack) | Garry Tan | MIT |
| `arsenal-ui-ux-pro-max` | 7 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | nextlevelbuilder | MIT |
| `day-trader-skill` | 11 | [Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill) | Jake Schincariol | MIT |
| `arsenal-ponytail` | 7 | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Dietrich Gebert | MIT |
| `arsenal-claude-mem` | 34 | [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | thedotmack | AGPL-3.0 |
| `arsenal-prompt-master` | 1 | [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master) | nidhinjs | MIT |
| `arsenal-agent-reach` | 1 | [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Panniantong | MIT |
| `arsenal-omniroute` | 46 | [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute) | cheaper-inference | MIT |
| `founder-skill` | 11 | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) | Jake Schincariol | MIT |
| `arsenal-n8n-workflows` | 1 | this repo (library pulled live from [Zie619/n8n-workflows](https://github.com/Zie619/n8n-workflows)) | Sahil Bagaria / Zie619 | MIT |
| `arsenal-hyperframes` | 9 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | HeyGen | Apache-2.0 |

Skill counts are what the makers' repos held on 19 December 2026; the GitHub Action keeps the lists in step as makers add or remove skills.

## Licenses and credit

Every skill belongs to its maker and is used under that maker's license, linked in the table above. claude-mem is AGPL-3.0; HyperFrames is Apache-2.0.

The marketplace file, this README, the refresh script and the `arsenal-n8n-workflows` plugin are © 2026 Sahil Bagaria, released under the MIT License (see `LICENSE`). Anyone can clone, fork, use and change them.

## Requirements some packs have

- **OmniRoute** skills need the `omniroute` CLI, and the `omni-*` ones a running OmniRoute server.
- **gstack** browser skills need its full install (Playwright Chromium).
- **arsenal-claude-mem** search skills need claude-mem's memory worker; this pack installs the skills only, not its hooks.
- **HyperFrames** rendering needs its CLI (`npx hyperframes`) and Node.js.
- **n8n-workflows** needs `git` and network access to GitHub; it clones or pulls the library on each use.
