# Data flow

NumPy generator → integer-cent frames → transactional in-memory SQLite → validated facts view → Pandas reports → Streamlit and CSV.

The optional initialization command backs up the same validated snapshot to disk for external SQL clients. The UI caches serializable results across sessions and never shares a mutable connection. Restart after changing generator or schema. SQL reports use a fresh snapshot on cache miss. Only repository queries are selectable.

The scenario engine consumes full-year spend weights and independent editable assumptions. It returns per-channel and total frames without mutating the ledger. Unit tests exercise the solver independently of the UI. For production, separate ingestion from reporting, version snapshots and response estimates, authenticate access and monitor drift.
