# Finora MVP persistence

This SQLite schema is the MVP stand-in for shared state. Tests use the
in-memory store by default and exercise the SQLite adapter separately.

Initialize the database from this directory in Git Bash:

```sh
sqlite3 finora.db < schema.sql
```

Pass the initialized `sqlite3.Connection` to `SqliteSnapshotStore`. The store
owns the commit transaction and returns stored metadata and canonical JSON,
not rehydrated snapshots. Snapshot and outbox timestamps use the latest source
artifact's receipt time, or `NULL` when no artifact is available.
