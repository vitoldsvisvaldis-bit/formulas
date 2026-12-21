-- GG Edge Data Fabric: proposed SQLite schema v0.1
-- Apply only to a new/staging DB after review. Not a migration for an existing DB.
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA synchronous = FULL;

CREATE TABLE IF NOT EXISTS raw_frames (
  raw_frame_id INTEGER PRIMARY KEY AUTOINCREMENT,
  node_id TEXT NOT NULL,
  device_id TEXT NOT NULL,
  received_at TEXT NOT NULL,
  protocol_version TEXT NOT NULL DEFAULT 'legacy-v1',
  raw_payload TEXT NOT NULL,
  parser_version TEXT NOT NULL,
  parse_status TEXT NOT NULL CHECK (parse_status IN ('parsed','invalid','quarantined')),
  parse_error TEXT
);
CREATE INDEX IF NOT EXISTS idx_raw_frames_device_time ON raw_frames(device_id, received_at);

CREATE TABLE IF NOT EXISTS events (
  event_id TEXT PRIMARY KEY,
  event_type TEXT NOT NULL,
  schema_name TEXT NOT NULL,
  schema_version INTEGER NOT NULL,
  node_id TEXT NOT NULL,
  device_id TEXT NOT NULL,
  boot_id TEXT NOT NULL,
  source_sequence INTEGER,
  occurred_at TEXT,
  received_at TEXT NOT NULL,
  envelope_json TEXT NOT NULL,
  raw_frame_id INTEGER REFERENCES raw_frames(raw_frame_id),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE INDEX IF NOT EXISTS idx_events_device_received ON events(device_id, received_at);
CREATE INDEX IF NOT EXISTS idx_events_type_received ON events(event_type, received_at);

CREATE TABLE IF NOT EXISTS measurements (
  measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
  event_id TEXT NOT NULL REFERENCES events(event_id),
  field_key TEXT NOT NULL,
  value_num REAL,
  value_text TEXT,
  unit TEXT NOT NULL,
  quality TEXT NOT NULL CHECK (quality IN ('valid','suspect','invalid','missing','stale')),
  calibration_id TEXT,
  UNIQUE(event_id, field_key)
);
CREATE INDEX IF NOT EXISTS idx_measurements_field ON measurements(field_key, measurement_id);

CREATE TABLE IF NOT EXISTS outbox (
  event_id TEXT PRIMARY KEY REFERENCES events(event_id) ON DELETE RESTRICT,
  status TEXT NOT NULL CHECK (status IN ('pending','in_flight','retry_wait','acked','rejected','quarantined')) DEFAULT 'pending',
  attempt_count INTEGER NOT NULL DEFAULT 0,
  next_attempt_at TEXT,
  lease_owner TEXT,
  lease_until TEXT,
  last_error TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  acked_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_outbox_due ON outbox(status, next_attempt_at, created_at);

CREATE TABLE IF NOT EXISTS inbox_dedupe (
  consumer_id TEXT NOT NULL,
  event_id TEXT NOT NULL,
  persisted_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(consumer_id, event_id)
);

CREATE TABLE IF NOT EXISTS nodes (
  node_id TEXT PRIMARY KEY,
  role TEXT NOT NULL,
  last_seen_at TEXT,
  software_version TEXT,
  config_revision TEXT,
  health_state TEXT NOT NULL DEFAULT 'unknown'
);

CREATE TABLE IF NOT EXISTS sync_state (
  peer_node_id TEXT NOT NULL,
  stream_name TEXT NOT NULL,
  last_success_at TEXT,
  last_batch_id TEXT,
  last_error TEXT,
  PRIMARY KEY(peer_node_id, stream_name)
);

CREATE TABLE IF NOT EXISTS commands (
  command_id TEXT PRIMARY KEY,
  target_device_id TEXT NOT NULL,
  action TEXT NOT NULL,
  parameters_json TEXT NOT NULL,
  issued_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  issuer_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('queued','sent','accepted','rejected','expired','completed','failed')),
  result_json TEXT
);

CREATE TABLE IF NOT EXISTS audit_events (
  audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
  occurred_at TEXT NOT NULL,
  actor_id TEXT NOT NULL,
  action TEXT NOT NULL,
  target TEXT,
  result TEXT NOT NULL,
  details_json TEXT
);
