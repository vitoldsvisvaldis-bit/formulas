# SQL template notes

`sqlite_core_schema.sql` is a **proposed schema template** for a new staging database. It is not a migration for any existing `app.db`, ERICA database or historical project store.

Before using it:

1. identify the actual DB path and owner;
2. back up the current DB using an application-consistent method;
3. inspect the existing schema and version;
4. apply this schema only to a new staging DB;
5. run ingestion and replay tests;
6. validate backup/restore;
7. promote only with an explicit rollback path.

`PRAGMA synchronous = FULL` is conservative but may affect throughput; measure on the target SD/storage. WAL mode is not a substitute for backups.
