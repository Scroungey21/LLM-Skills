---
name: download-drive
description: Keep downloads and heavy project resources off the C: drive. Use whenever you are about to download, extract, clone, install or fetch anything (model weights, release binaries, datasets, packages, archives, Docker or build caches), or run a command that writes large caches or temp files. Default is a temp folder inside the project; ask the user for a drive only when that is not enough. Applies to temporary and permanent files alike.
---

# Download drive

The user does not want the C: drive used for downloads or project resources, especially heavy ones, whether temporary or permanent. This holds in every project and every session.

## The rule

1. **Default location: a temp folder inside the project folder**, one subfolder per download: `<project>\temp\<name>\`. Do not ask first.
2. **Ask which drive to use only when necessary**, that is when:
   - the project drive does not have the free space (check it first), or
   - the thing is permanent, shared between projects or too big to live in a repo folder (model libraries, datasets), or
   - there is no project folder (a chat with no folder).
   When you ask, name the item, its size, and the drives with free space, and put the project drive first.
3. **Never silently fall back to C:.** If a path you were about to use is on C:, stop and pick again. This includes the system temp folder, the user profile, `%LOCALAPPDATA%`, `%APPDATA%`, `~/.cache` and any scratchpad on C: for anything big.
4. **Clean up:** delete the temp subfolder when the work is done unless the user said to keep it. Say what was removed.
5. **Keep it out of version control:** add `temp/` to the project's `.gitignore` (create the line if missing). Do not commit downloads.

## Before every download

- Name the **source** (official release page or repository the user gave you) and the **size** if known, and check the project drive has room: `Get-PSDrive` (PowerShell) or `(Get-Item <path>).PSDrive`.
- Verify a published checksum before running or unpacking an executable.
- A download still needs the user's go-ahead under the usual rules; this skill only decides *where* it goes.

## Stop tools from writing to C: behind your back

Set these for the commands you run (PowerShell syntax, paths are examples on the project drive):

```powershell
$t = "<project>\temp"
$env:TEMP = "$t\tmp"; $env:TMP = "$t\tmp"
$env:HF_HOME = "$t\hf"                 # Hugging Face models and datasets
$env:UV_CACHE_DIR = "$t\uv"
$env:PIP_CACHE_DIR = "$t\pip"
$env:npm_config_cache = "$t\npm"
$env:CARGO_HOME = "$t\cargo"           # only if the user agrees to a project-local cargo
$env:XDG_CACHE_HOME = "$t\cache"
```

Create the folders first. For one-off downloads, pass an explicit output path instead of relying on the tool's default (`-OutFile`, `--output-dir`, `--local-dir`, `git clone <url> <path>`). Docker and WSL images live on C: by default and cannot be redirected by an env var; ask the user before pulling one.

## Report what still lands on C:

If a tool writes to C: anyway (an app's own logs, native unpacking, WebView2 data, an installer), do not hide it. Say what, how big, and whether it can be moved. If something already landed on C: this session, list it with sizes and ask before moving or deleting it.

## Origin

The user stated this rule on 2026-12-06: stop using C: for downloads, ask which drive for project resources and downloads, temporary or permanent, always prefer a temp folder inside the project, ask only when necessary.
