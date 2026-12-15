# Troubleshooting

## Piers RC2 tries to open an older database

**Symptom:** Kodi 22 Piers RC2 uses `MyVideos150.db`, but KSCleaner asks for an older file, such as `MyVideos143.db`.

With upstream 1.0.10 and 1.0.10a, a previously saved local filename can still take precedence even when **Auto** correctly detects the current database. The field is hidden in Auto mode. This was reproduced on a disposable Kodi 22 RC2 profile; it is one possible cause, not a diagnosis of every startup error.

1. Open **KSCleaner → Settings → General**.
2. Temporarily set **Kodi Database Selection Mode** to **Manual** to show **Local Video Database Name**.
3. If the field contains a stale filename, set it to `None`. Do the same for **Local Music Database Name** only if it contains an old filename too.
4. Set **Kodi Database Selection Mode** back to **Auto**, save, and reopen the add-on.
5. If the error persists, note the requested filename and whether it appeared immediately or only when opening a specific tool.

Do **not** rename, move or delete a database to make it fit the error message.

## Startup or connection errors

- Check [Database setup](Database-Setup.md) for the expected version and database type.
- For a local library, confirm that the current Kodi profile has initialized its library and that both the video and music database selections are correct.
- For MySQL, first verify that Kodi itself can see the shared library. Check that the active Kodi profile is using the intended server and schema. Stock releases can include credentials in debug output, even for failed attempts.

## Share a useful report

Include the Kodi version/build, platform, KSCleaner version, Local or MySQL, selection mode, menu path and the exact error with sensitive values removed. Share only the relevant lines from Kodi’s log or the add-on’s [Log Viewer](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/View-Logs). Remove account names, passwords, tokens, connection strings and private paths before posting.

[Back to wiki home](Home.md)
