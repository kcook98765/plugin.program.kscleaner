# Backups and maintenance

## Before changing a database

| Library type | Backup to use |
| --- | --- |
| **Local Kodi (SQLite)** | Open **Database Backups** in KSCleaner. Select the relevant Video, Music, or Textures database. Note the destination shown when it completes. |
| **Shared MySQL** | Back up the relevant schema on the database server and confirm you can restore it. KSCleaner’s built-in backup is for local SQLite databases. |

A Textures database backup does not include the actual cached artwork files. Use a separate Kodi profile or filesystem backup if you need those files or other add-on data. For a shared database, coordinate with other clients before changing or restoring it.

## Choose a maintenance action

**Database Maintenance** is optional in the add-on settings. Use **Statistics** first to see what the database contains and how much space it uses.

- **Statistics** reports size and usage. Compare it before and after maintenance rather than assuming there is space to reclaim.
- **Reindex** rebuilds indexes. It writes to the selected database, so back up first.
- **Shrink/Vacuum** reclaims unused space where supported. Run it when the library is idle and let it finish; the runtime can vary with database size and storage speed.

For screenshots, see Jeff’s [Database Backup](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/Database-Backup) and [Maintenance](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/Maintenance) pages.

[Back to wiki home](Home.md)
