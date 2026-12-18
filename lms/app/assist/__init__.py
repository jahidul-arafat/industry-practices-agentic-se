"""2.5 (Master Prompt 05): the LMS assistant.

Layer 1 (engine.py) is deterministic and always on: it is the single source of every fact (tasks, deadlines, priorities,
estimates, counts). Layer 2 (gateway.py) is optional: a user's own AI provider may only phrase or explain what Layer 1
computed; its output is validated against a schema and the Layer 1 facts, and anything invalid is dropped."""
