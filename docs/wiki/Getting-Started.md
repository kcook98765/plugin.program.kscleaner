# Getting started

1. **Choose a build.** Download the add-on ZIP from [Jeff’s 1.0.10 release](https://github.com/jbinkley60/plugin.program.kscleaner/releases/tag/kscleaner_v1.0.10). Grab the add-on ZIP, not the GitHub “Source code” archive. The [1.0.10a prerelease](https://github.com/jbinkley60/plugin.program.kscleaner/releases/tag/kscleaner_v1.0.10a) is an optional test build for the artwork validator.
2. **Install from ZIP.** In Kodi, open **Add-ons → Install from zip file** and pick the downloaded file. If prompted, Kodi may require **Settings → System → Add-ons → Unknown sources**. Only enable it for packages you trust. If installation reports a dependency error, confirm the official Kodi Add-on repository is enabled; the add-on declares the MySQL Connector/Python dependency even when you use a local library.
3. **Check the database.** Open **Add-ons → Program add-ons → Kodi Selective Cleaner**. Local Kodi libraries normally require no name changes. Shared MySQL users should review [Database setup](Database-Setup.md) before continuing.
4. **Back it up.** Follow [Backups and maintenance](Backups-and-Maintenance.md). Make sure you know where the backup went and which database it covers.
5. **Start with one table.** Open **Video DB Data Analyzer**, choose a table, then **Analyze Table**. Read the report before choosing any Clean operation. If all you need is a record of what you found, [export a CSV](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/Export-to-CSV-File) or save the report rather than applying changes.

If the add-on cannot open a database, see [Troubleshooting](Troubleshooting.md) before changing any database files.

[Back to wiki home](Home.md)
