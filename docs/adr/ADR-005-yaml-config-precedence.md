# ADR-005: YAML config with flag > file > default precedence and a setup wizard

- **Date**: 2026-09-26
- **Status**: Accepted

## Context

Users want every behavior controllable with flags and also persistent personal defaults.

## Decision

`config.yaml` in the OS config folder (platformdirs), parsed with `yaml.safe_load`; each key resolves flag > file > default; `lectr setup` asks for each key with the same validators and writes the file atomically.

## Rationale

One validator set for flags, file, and wizard; `lectr config show` explains where each value came from; `convert` never blocks on prompts.

## Consequences

- **Positive**: scriptable and friendly.
- **Negative**: adds PyYAML and platformdirs.
- **Follow-ups**: none.

## Alternatives Considered

- TOML — the standard library can read but not write it.
- Flags only — long, repeated commands.
