<p align="center">
  <img src="./docs/banner.png" alt="Immersive-Light-Effect-Development-Skill" width="100%" />
</p>

<h1 align="center">HarmonyOS Immersive Light Skill</h1>

<p align="center">
  <strong>HarmonyOS Immersive Light &amp; Liquid Glass Agent Skill · Dual hdsMaterial / uiMaterial Stack · 23 Static Audits</strong>
</p>

<p align="center">
  <a href="./README.md">简体中文</a> · <strong>English</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Agent%20Skill-npx%20skills%20add-7C3AED?style=flat-square" alt="Agent Skill" />
  <img src="https://img.shields.io/badge/HarmonyOS-API%2023--26.0.1-111111?style=flat-square" alt="HarmonyOS API 23-26.0.1" />
  <img src="https://img.shields.io/badge/Audit-23%20Rules%20%C2%B7%20SafeArea-A855F7?style=flat-square" alt="23 Audit Rules" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#installing-to-your-coding-agent"><strong>One-Line Install</strong></a> ·
  <a href="#update-this-skill"><strong>Update</strong></a> ·
  <a href="#what-can-this-skill-do-for-you">Core Capabilities</a> ·
  <a href="#how-to-use-it-try-asking-your-agent-like-this">Prompts &amp; Audit</a> ·
  <a href="#project-structure">Project Structure</a> ·
  <a href="#license">License</a>
</p>

---

> Cure the "mysterious glitches" in HarmonyOS liquid glass and immersive window development — have your Coding Agent consult the SDK specs before writing code, then run a built-in static audit afterward.

Trying to add translucent **Immersive Light**, spatial navigation, and adaptive window avoidance across HarmonyOS 6.1+ (API 23) through API 26.0.1 often goes sideways in practice:

- You wire up `.systemMaterial(...)`, run the app confidently, and nothing happens except a cold `Material inactive: out of scope` in the logs;
- You pass `undefined` to disable a component's default material effect, only for it to stubbornly revert to the default material (to truly turn it off, you need `uiMaterial.Material.empty`);
- You casually add `.barWidth('100%')` to floating `Tabs`, or omit `ignoreLayoutSafeArea` / `expandSafeArea`, turning the floating capsule bar into a giant brick or launching it upward by one status-bar height;
- You mix up `hdsMaterial` (API 23+) and `uiMaterial` (API 26.0.0+), or forget the `deviceInfo.apiAvailable(...)` guard on older versions;
- You implement freeform window caption-button avoidance, yet divide `TitleButtonRect` (which is already in `vp`) by `px2vp` again, making the buttons collide right into each other;
- You accidentally layer glass over playing video, stack two blur layers on the same backdrop, or `new` material instances repeatedly inside `build()`, sending GPU power draw through the roof.

**`immersive-light-effect-development`** is the "HarmonyOS Immersive Light Pitfall Navigator" built for your AI coding partner — packaging official dual-stack specs, battle-tested layout patterns, and a read-only audit script into a directly invocable Agent Skill.

---

## What Can This Skill Do for You?

- **[Adapt atomic services](references/atomic-service.md)**. Check `app.bundleType` and API eligibility, preserve existing navigation, and keep controls clear of the menu capsule. ArkUI materials support atomic services from 26.0.0. Adaptive sidebars for standard `Tabs` require 26.0.1.
- **Navigate the Dual Stack Clearly**: Distinguishes `hdsMaterial` in `@kit.UIDesignKit` for HarmonyOS 6.1.0 (API 23+) from `uiMaterial` in `@kit.ArkUI` for API 26.0.0+, automatically adding `deviceInfo.apiAvailable(...)`, `getSystemMaterialTypes()`, and `isImmersiveMaterialSupported()` probes plus fallback branches for older OS versions.
- **Coordinate Materials & Safe Areas**: Covers `HdsNavigation` / `Navigation` gradual scroll blur, `HdsTabs` / `Tabs` floating capsule bottom bars, `MiniBar` with Adaptive Handedness (`adaptToHandedness`), AlphabetIndexer bubbles, `.background()` / `.expandSafeArea()` / `.ignoreLayoutSafeArea()` combinations, plus avoidance for phone floating windows (`FLOATING`), foldable screens, punch-hole cutouts, and freeform window title-bar buttons.
- **Bake Performance & Polish Into Standards**: Automatically avoids nested subtree materials, duplicate blur on the same backdrop, opaque `materialColor` occlusion, invalid `colorInvert` setups, and `applyShadow: false` shadow conflicts, while reusing material instances via static caching.
- **Built-In Static "Health Check"**: Bundles the read-only script [`scripts/audit_hds_effects.py`](scripts/audit_hds_effects.py) to scan a project's SDK version settings, material/window signals, and 23 common failure patterns in one command (supporting Markdown and `--json` output).

---

## Installing to Your Coding Agent

> Repository: `peryixing-lab/Immersive-Light-Effect-Development-Skill`
> Installed skill name: `immersive-light-effect-development`

### 1. Quick One-Line Install (Recommended)

For a first install, use **Node.js 22.20+** and choose one command below. Already installed? [Update this skill](#update-this-skill).

**Install globally** to use the skill in all HarmonyOS projects.

```bash
npx skills add peryixing-lab/Immersive-Light-Effect-Development-Skill -g
```

**Install for one project** by running this command from the project root.

```bash
npx skills add peryixing-lab/Immersive-Light-Effect-Development-Skill -p
```

Want to try it without writing files to disk? You can generate an ephemeral context prompt or launch an Agent directly:

```bash
npx skills use peryixing-lab/Immersive-Light-Effect-Development-Skill@immersive-light-effect-development
```

For CI scripts or targeting a specific tool without interactive prompts, add `-a <agent>` and `-y`:

```bash
npx skills add peryixing-lab/Immersive-Light-Effect-Development-Skill -g -a claude-code -y
```

#### Update This Skill

If you installed with the [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update), choose the command that matches your original installation. Each command updates only this skill.

For a **global installation**, run this from any directory.

```bash
npx skills update -g immersive-light-effect-development
```

For a **project installation**, run this from the HarmonyOS project root.

```bash
npx skills update -p immersive-light-effect-development
```

For a **Git clone**, run `git pull --ff-only` in the cloned directory. If you used DevEco Code method B below, you can run this command from any directory.

```bash
git -C ~/.config/deveco/skills/immersive-light-effect-development pull --ff-only
```

For a ZIP or manual installation, download the latest version and replace the original skill folder. Start a new session after updating. If you use DevEco Code, restart it.

### 2. Supported Coding Agents Quick Reference

The table below maps common tools to their `--agent` flags, default directories, and session invocation methods (see the [Vercel Skills CLI Docs](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) for the full supported list):

| Tool | `--agent` Flag | Project Directory | Global Directory (`-g`) | How to Invoke in Session |
|---|---|---|---|---|
| **Claude Code** | `claude-code` | `.claude/skills/` | `~/.claude/skills/` | Type `/immersive-light-effect-development` or ask directly |
| **Codex** | `codex` | `.agents/skills/` | `~/.agents/skills/` | Mention `$immersive-light-effect-development` |
| **Cursor** | `cursor` | `.agents/skills/` | `~/.cursor/skills/` | Auto-triggers when mentioning the skill or immersive light tasks |
| **OpenCode** | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` | Specify the skill name in a new session |
| **Antigravity** | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` | Describe your HarmonyOS light-effect task or name the skill |
| **Gemini CLI** | `gemini-cli` | `.agents/skills/` | `~/.gemini/skills/` | Auto-triggers; verify with `/skills list` |
| **GitHub Copilot** | `github-copilot` | `.agents/skills/` | `~/.copilot/skills/` | Mention the skill in chat or describe the related task |
| **Trae / Trae China** | `trae` / `trae-cn` | `.trae/skills/` | `~/.trae/skills/` | Trigger by name or keywords in a new session |
| **Cline / Zed** | `cline` / `zed` | `.agents/skills/` | `~/.agents/skills/` | Mention the skill in chat or ask directly |
| **Other Tools** | `windsurf`, `kiro-cli`, `codebuddy`, `qoder`, `qoder-cn`, `roo`, `amp`, etc. | See [official supported list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | See [official supported list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | Trigger by name or keywords in a new session |

> Tip: Most modern tools scan the shared `.agents/skills/` or `~/.agents/skills/` directories. If you install globally into `~/.agents/skills/` or `~/.claude/skills/` with `-g`, multiple tools including **DevEco Code** and **DeepSeek Harness** can reuse it automatically without duplicate copies.

### 3. Tool-Specific / GUI / Manual Installation

If you use a HarmonyOS-specific tool or prefer not to rely on `npx`, follow the matching setup option below:

[DevEco Code](#deveco-code) · [DeepSeek Harness](#deepseek-harness) · [Gemini CLI](#gemini-cli) · [WorkBuddy](#workbuddy) · [Manual Installation](#manual-installation)

#### DevEco Code

- **Method A (Recommended, Zero Duplicate Config)**: If already installed via `npx skills add ... -g` into `~/.agents/skills/` or `~/.claude/skills/`, DevEco Code automatically scans and loads it at startup with no extra steps.
- **Method B (Dedicated Global Directory)**: Clone into `~/.config/deveco/skills/` (note `~/.config/deveco/`, not `~/.deveco/`):

  ```bash
  mkdir -p ~/.config/deveco/skills
  git clone --depth 1 https://github.com/peryixing-lab/Immersive-Light-Effect-Development-Skill.git \
    ~/.config/deveco/skills/immersive-light-effect-development
  ```

- **Method C (Current HarmonyOS Project Only)**: Run from the target project root (uses `git archive` to export cleanly without leaving a nested `.git` directory inside your project):

  ```bash
  skill_checkout="$(mktemp -d)"
  git clone --depth 1 https://github.com/peryixing-lab/Immersive-Light-Effect-Development-Skill.git "$skill_checkout"
  mkdir -p .deveco/skills
  git -C "$skill_checkout" archive --prefix=immersive-light-effect-development/ HEAD \
    | tar -x -C .deveco/skills
  rm -rf "$skill_checkout"
  ```

> **Activation Tip**: DevEco Code loads skill configurations at startup, so please **restart DevEco Code** after installing or updating. If stored elsewhere, you can also append the path under `skills.paths` in `deveco.json`.

#### DeepSeek Harness

If you already installed to project `.agents/skills/` or global `~/.agents/skills/`, DeepSeek Harness (`dsh`) automatically detects it; you can also install standalone into `$DSH_HOME/skills` (defaults to `~/.dsh/skills/`):

```bash
dsh_skill_root="${DSH_HOME:-$HOME/.dsh}/skills"
mkdir -p "$dsh_skill_root"
git clone --depth 1 https://github.com/peryixing-lab/Immersive-Light-Effect-Development-Skill.git \
  "$dsh_skill_root/immersive-light-effect-development"
```

For project-only use, copy the full folder to `.dsh/skills/immersive-light-effect-development/` in your project root. See the [DeepSeek Harness Skill Directory Docs](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.zh.md).

#### Gemini CLI

Besides `npx skills add ... -a gemini-cli`, you can also install using Gemini CLI's native command:

```bash
gemini skills install https://github.com/peryixing-lab/Immersive-Light-Effect-Development-Skill.git
```

After installation, verify in a session with `/skills list`. See the [Gemini CLI Skills Docs](https://geminicli.com/docs/cli/skills/).

#### WorkBuddy

Ideal for GUI-only upload:

1. Click **Code → Download ZIP** on the GitHub repo page (or clone locally and run the packaging command below):
   ```bash
   git archive --format=zip --output=../immersive-light-effect-development.zip HEAD
   ```
2. Open **Skills → Add Skill → Upload Skill** in WorkBuddy and select the local skill folder or ZIP archive.
3. Once uploaded, search for `immersive-light-effect-development` under installed skills. See the [WorkBuddy Skills Docs](https://cloud.tencent.com/document/product/1831/134432).

#### Manual Installation

For any tool compatible with the [Agent Skills specification](https://agentskills.io), simply rename the full directory containing `SKILL.md`, `references/`, and `scripts/` to `immersive-light-effect-development` and place it inside the tool's skills root directory.

### 4. Check & Uninstall

```bash
# List project and global installations
npx skills list
npx skills list -g

# Check for updates without installing them
npx skills check
```

If an update is available, [update this skill](#update-this-skill) in its original scope. To uninstall, choose one of the following commands.

```bash
# Remove from the current project
npx skills remove immersive-light-effect-development

# Remove globally
npx skills remove -g immersive-light-effect-development
```

---

## How to Use It? Try Asking Your Agent Like This

Once installed, open your HarmonyOS project and give your Agent real-world development scenarios like these:

- **Atomic services on API 26.0.1**
  > Add Immersive Light to the detail page of this atomic service. Keep the existing navigation, check long titles for menu capsule overlap, and preserve support for 26.0.0 devices. Identify APIs that need a separate version guard.
- **Greenfield Integration + Version Fallback**
  > Use `immersive-light-effect-development` to inspect the current project's SDK and material configuration. Implement a native scrolling title bar and floating bottom tabs for the home page, preserve the existing navigation structure, and explain the fallback behavior for phone floating windows and older OS versions.
- **Troubleshooting (Floating Bar Shifting / Inactive Material)**
  > Troubleshoot why the floating `Tabs` bottom bar shifts upward, stretches full-width, or reports `Material inactive: out of scope`. Verify the safe-area chain, floating conditions, and bottom-bar anchors first, then provide a minimal fix.
- **Freeform Windows & Multi-Device Adaptation**
  > Inspect the current project's avoid-area and freeform window title-bar implementation, checking `TitleButtonRect` units, four-sided punch-hole calculations, and whether any lifecycle listener cleanup is missing.

### Run the Read-Only Audit Script Standalone

Even without starting an Agent, you can run a quick static check on any HarmonyOS project with Python 3:

```bash
python3 scripts/audit_hds_effects.py /path/to/harmonyos-project
python3 scripts/audit_hds_effects.py /path/to/harmonyos-project --json
```

The read-only audit checks `app.json5`, `module.json5`, `build-profile.json5`, and ArkTS/TS sources for bundle types, SDK versions, material conflicts, and window listeners. The JSON field `bundle_types` maps each app manifest to its bundle type. Atomic services get additional checks for HDS materials and menu capsule callbacks. Verify findings against the actual product build, especially for shared code or guards in other files. Check visuals and power consumption on a device.

Run `python3 -B -m unittest discover -s tests` from the repository root to test the auditor.

---

## Project Structure

| File | Purpose |
|---|---|
| [`SKILL.md`](SKILL.md) | Main skill entry point: integration decisions, core rules, and standard workflows |
| [`references/atomic-service.md`](references/atomic-service.md) | Atomic service API eligibility, title bar material examples, and menu capsule avoidance |
| [`references/hds-material.md`](references/hds-material.md) | Deep dive on dual `hdsMaterial` vs `uiMaterial` stacks, navigation/tab-bar patterns, power optimization, and FAQ cheat sheet |
| [`references/immersive-window.md`](references/immersive-window.md) | `.background()` / `.expandSafeArea()` / `.ignoreLayoutSafeArea()` matrix, avoid-area templates, and freeform window caption-button templates |
| [`references/quality-checklist.md`](references/quality-checklist.md) | Pre-release checklist: active scope, multi-device form factors, power control, and build configuration |
| [`references/sources.md`](references/sources.md) | Index of corresponding official Huawei guides, API references, and sample projects |
| [`scripts/audit_hds_effects.py`](scripts/audit_hds_effects.py) | Read-only static audit script to quickly locate config and code pitfalls |

---

## Reference Documentation

- [Claude Code Skills Docs](https://code.claude.com/docs/en/skills)
- [Codex Skills Docs](https://developers.openai.com/codex/skills)
- [OpenCode Skills Docs](https://opencode.ai/docs/skills/)
- [DeepSeek Harness Skill Directory Docs](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.zh.md)
- [Gemini CLI Skills Docs](https://geminicli.com/docs/cli/skills/)
- [Vercel Skills CLI Supported Agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

## License

Original documentation and audit scripts in this repository are licensed under the [MIT License](LICENSE). Referenced official documentation and third-party samples are subject to their respective copyrights and licenses.
