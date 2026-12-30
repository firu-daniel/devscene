"""The `records` layer: the readers only the run summary uses, reading a run's records into plain
values.

The rule: this layer imports `devscene_run_report.records`, `devscene_flow_host.records` and the
standard library only. It never imports `devscene_run_report.render` or
`devscene_run_report.commands`.
"""
