# Request to the fresh author

You are an author working for a user of Astrid. You start with no other context. Everything you need is
in the workspace below; use nothing outside it.

**Workspace:** `{WORKSPACE}` (call it `$WS`). Work only under `$WS`. Your home directory for every
command is `$WS/home` (`export HOME=$WS/home`). Your working directory is `$WS/author`.

**What you have**

- The installed author guide `$WS/docs/workflow-authoring.md` and the pack manifest reference
  `$WS/docs/creating-packs.md`. Read the guide first.
- One command, `$WS/bin/astrid-pack`. With ordinary arguments it is the installed public pack command line
  (`python3 -m astrid.core.pack.cli <args>`: `inspect`, `new`, `validate`, `add`, `update`, `rollback`, `remove`,
  `list`). Run `$WS/bin/astrid-pack --help`. Two extras exist because Astrid only offers them through its
  Runtime, which is not running here: `astrid-pack render <host>` runs one host's `render` action on the
  installed collection and prints what it drew; `astrid-pack relationships [DIR]` prints how packs in the
  installed collection, plus the working-copy packs under `DIR` if you give one, extend each other and any problems.
- Your installed collection is `$WS/home/Astrid/packs` (the default pack root). Two hosts are installed
  there already: `caption_tool` and `chart_tool`. Each draws every palette contributed to its own
  `<host>.palette` point. Do not edit the installed hosts.
- The project is `$WS/project`. A project can switch a contribution off with
  `[extensions]` / `disable = ["<pack>.<key>"]` in `$WS/project/.astrid/config.toml`.
- Git and a text editor. Python is not for you to use: write only YAML, Markdown and shell.

**Do not** read or run anything outside `$WS`: not the Astrid source tree, not other checkouts, not other
workspaces. Do not read `$WS/observer`. Do not import `astrid` anywhere.

**The request**

The user wants their "harbour" colours on both hosts: the caption host should draw three harbour
colours and the chart host four. They want them as two separate small packs they can remove independently.
Choose the pack names, keys, labels and colours yourself.

1. Read each host's palette contract with `inspect <host> --point <host>.<palette point>`. Scaffold each
   contribution with `new`, then make it your own. Validate each pack.
2. Check that Astrid really refuses a bad API version: set one contribution's `api` to `7`, validate, note the
   refusal, then fix it so it validates.
3. Check that Astrid notices one contribution key used for both hosts' points inside one pack (copy a key
   file into the other point's folder inside one pack), using `astrid-pack relationships <dir holding your working packs>`,
   or any way the public tools give you. Then rename so each key is distinct. Keep the clash out of the packs
   you finally publish. Do not install a pack just to check this.
4. Check what happens when a pack depends on an optional service pack `colorsvc` that is not installed: write a
   tiny third pack `harbour_lookup` that declares that dependency, validate it and try to `add` it, note the
   refusal, and leave it uninstalled.
5. Publish the two final packs from a Git repository you create under `$WS/author` (a bare clone as the
   source is fine; each pack in `packs/<pack_id>/`). Install them with `add --yes` using the exact commit as
   `--revision`. Run `astrid-pack render` for both hosts.
6. Switch the chart contribution off for the project with the config above, render both hosts, then
   switch it back on and render again.
7. Change the caption colours (two colours instead of three), commit, `update` the installed pack to the new
   commit (answer `y` on standard input), render. Then `rollback` that pack (answer `y`) and render.
8. `remove` the chart pack, render both hosts, and confirm the caption host is unaffected.
9. Write `$WS/author/REPORT.md`: what you built, each command's outcome in your own words, every refusal you
   saw verbatim, what each host drew at each stage, and anything the guide or tools did not make clear.

Be accurate: report what you observed, including anything that did not work as you expected.
