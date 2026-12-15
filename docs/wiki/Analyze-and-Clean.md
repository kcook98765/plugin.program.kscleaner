# Analyze and clean

## Review an analyzer result

1. Make a [backup appropriate to your database](Backups-and-Maintenance.md).
2. Open **Video DB Data Analyzer** or **Music DB Data Analyzer** and choose the table relevant to the problem.
3. Choose **Analyze Table**. Identify the entries and compare them with what you see in Kodi. Some analyzer paths use temporary working tables; do not assume a read-only database connection is supported.
4. Use the report or export to record what you found. Choose **Clean** only when you understand which entries that specific action will affect.

An orphaned record is a database entry whose expected link no longer exists. A highlighted line calls out a finding; it does not establish that cleaning everything in the report is appropriate. Avoid **Clean All** for a first pass.

## Duplicate Video Media Analysis

The duplicate report flags library entries using Kodi’s metadata and file references. A matching title or path is not a byte-for-byte comparison. Check the listed versions, episodes and paths before taking any action.

## Video Artwork Validation

Enable **Video Artwork Validation** in the add-on’s **Artwork** settings if the menu item is not visible. Pick the relevant media type and review the results before choosing an artwork cleanup action.

- A missing result concerns the artwork reference, not the video itself.
- A skipped URL has not necessarily failed validation. In particular, the validator skips HTTP artwork rather than checking that each URL serves an image.
- If a blank artwork entry stops analysis on 1.0.10, the optional [1.0.10a test build](https://github.com/jbinkley60/plugin.program.kscleaner/releases/tag/kscleaner_v1.0.10a) addresses that case. It does not change how the add-on selects the database at startup.

See Jeff’s [illustrated analyzer reference](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/Database-Analyzer) and [bulk action examples](https://github.com/jbinkley60/plugin.program.kscleaner/wiki/Bulk-Actions) for individual operations.

[Back to wiki home](Home.md)
