# Database setup

Open the add-on’s **Settings → General**. Choose the database type separately for video and music. A typical standalone Kodi install uses **Local** (SQLite) for both. If your Kodi library already uses a shared MySQL server, select **MySQL** for the corresponding database. Changing this setting does not migrate a library.

## Choose the naming mode

| Mode | When to use it |
| --- | --- |
| **Auto** | Start here on Kodi 22. KSCleaner asks Kodi which database names it is using. |
| **Default** | Use the standard database names the add-on knows for that Kodi major version. This is suitable for ordinary Kodi 19–21 local libraries. |
| **Manual** | Use an explicitly verified name when the normal choice does not match your setup. Verify the active library first; do not pick a file just because it exists. |

For a standard installation, the expected **local** filenames are:

| Kodi version | Video | Music |
| --- | --- | --- |
| 19 Matrix | MyVideos119.db | MyMusic82.db |
| 20 Nexus | MyVideos121.db | MyMusic82.db |
| 21 Omega | MyVideos131.db | MyMusic83.db |
| 22 Piers RC2 | MyVideos150.db | MyMusic84.db |

Names from development builds can differ. Older files may remain after an upgrade, so the presence of a file does not mean Kodi currently uses it. If Auto still opens an older filename, see the [stale local filename workaround](Troubleshooting.md#piers-rc2-tries-to-open-an-older-database).

## Shared MySQL library

Set up and verify Kodi’s library connection first using the [Kodi MySQL guide](https://kodi.wiki/view/MySQL/Setting_up_Kodi). KSCleaner looks at the active Kodi profile’s `advancedsettings.xml` for the relevant connection settings. Database type, video and music configuration, and the actual schema on the server all matter. If you use a custom database name, confirm which schema Kodi actually opens before analyzing or cleaning it.

Take a server-side backup before using tools that change shared data. Do not paste your `advancedsettings.xml` or raw logs into a public thread.

[Back to wiki home](Home.md)
