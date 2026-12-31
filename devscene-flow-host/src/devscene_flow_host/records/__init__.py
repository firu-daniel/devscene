"""The `records` layer: reads the repository's records — `devscene.config.json`, the
flow-progress ledger, the round and reviewer files, and the plugin's manifest, agent definitions
and return schemas — into plain values. It also holds the standard-library helpers that a writer of
such a record applies before it writes: `replace_file` (`records/atomic_file.py`), the
machine-path rewrite (`records/machine_paths.py`), and `one_line` and `encodable_line`
(`records/text.py`).

The rule: this layer imports the standard library and `devscene_flow_host.records` only, never
`graphscene`. It answers no GraphScene protocol.
"""
