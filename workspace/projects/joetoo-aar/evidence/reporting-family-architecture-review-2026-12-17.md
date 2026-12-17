# Reporting family review

The [published header](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/dev-util/script_header_joetoo/script_header_joetoo#L4009-L4190)
and the maintainer's native output establish the following baseline.
The local arithmetic edit in `j_msg` is separate from this published source.

- Both symbol branches construct a nonempty bracketed indicator, so the
  empty-message check for bit 1 has no ordinary demonstrated trigger.
- Bit 3 tests for an empty glyph inside a branch requiring that same
  glyph to be nonempty. Distinguish requested Unicode asset loss from
  policy-driven ASCII output.
- Bit 7 observes the final `j_msg` return. The decoder describes that
  particular failure. Broadening it to text delivery requires revising the
  diagnostic too. A returned success cannot establish physical rendering.
- `handle_result` loses the descriptive emit status when it calls
  `right_status`. A short-circuit fallback attached to the entire
  nonempty-test AND emit expression would also flag deliberate suppression.
  Guard emission separately. Invalid status currently returns 1 here,
  versus bit 2 in `right_status`. Severity enters arithmetic before the
  child validates it.
- A logging redirection on the special builtin colon can terminate the
  shell before any mask is returned. A new bit cannot repair this path.
  Reproduce in a child process and address the dependency as needed.
- The decoder returns its input mask on valid calls. Guard the call so
  normal nonzero mask returns cannot replace the operation outcome.
- The original positional storage protected nested calls. Prefer named
  state where safe, retaining documented per-call storage across re-entry.
  The maintainer approved `j_aar`, `hr_rs_ret`, `aar_hr_ret` and `aar_ret`.

See the [proposed contract](../CONTRACT.md) and [test matrix](../QUALIFICATION.md).
