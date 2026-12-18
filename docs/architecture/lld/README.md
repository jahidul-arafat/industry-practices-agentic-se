# Low-level design diagrams

Generated from `lms/app/architecture/specs.py` (components and flows) and the SQLAlchemy models (tables and foreign keys) by
`lms/app/architecture/diagrams.py`. The same drawings appear on the admin page `/admin/architecture`.

For each subsystem: `NN-name-component.svg` (pages → routes → logic → data → external), `NN-name-sequence.svg` (the main flow,
numbered; dashed arrows are replies or asynchronous steps) and `NN-name-data.svg` (tables, columns, foreign keys).
`00-hld-component.svg` shows the queueing choice and its alternatives.
