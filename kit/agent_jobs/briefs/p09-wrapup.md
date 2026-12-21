# Park job p09: wrap up the night on the Echo Park PC

Read `agent_jobs\briefs\park-common.md` first.

## Goal

Leave a clear record of what this night left on the PC, so that Hammad can remove it or keep it knowingly. Read-only apart from your report.

## Steps

1. Check that no tracker job and no feeder is still running, and that nothing of ours holds the GPU or the OBS virtual camera. List what is running, do not stop anything that is not ours.
2. Measure the size of the project folder, by subfolder (caches, environments, models, results).
3. Write `bakeoff\results\park_wrapup.md`:
   - what was installed outside the project folder tonight, as far as you can tell from the installed programs list and install dates (expected: Git, Codex CLI, Dollars MONO), and what was already there;
   - the size table;
   - what can be deleted to free the disk (the project folder), and what would be worth keeping for a second night (the folder as it is: environments and models take long to rebuild);
   - the three steps to remove our traces completely: delete the project folder and the link folder, remove the GitHub sign-in from Windows Credential Manager, uninstall what was installed for us;
   - anything odd you noticed on the PC that Hammad should know before the attraction opens (disk nearly full, a process left behind, an error dialog).
4. Do not delete, uninstall or sign out of anything yourself.

## Limits

- 15 minutes.

Your final message: follow `AGENTS.md`. Lead with one line: is anything of ours still running, and how much disk we use.
