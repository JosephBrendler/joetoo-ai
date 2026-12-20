# Focused consumer audit — 2026-12-17

The maintainer scanned the tracked upstream working tree based on
`b8b077fb` with local changes, including the development header. Recursive
grep reported 1,851 matching lines for handle_result and 15 for the decoder.
These counts include non-call references. The broader 2,034-line candidate
report included shifts, here-documents, unrelated masks and historical copies.

| Tracked decoder references | Lines | Interpretation |
|---|---:|---|
| KWin CLI | 7 | Five calls and two metadata entries |
| tmux-workflow | 2 | Two guarded decoder paths |
| Main header | 3 | Definition, diagnostic and usage |
| ShellCheck stubs | 3 | Declarations |
| Total | 15 | Seven call lines in two application files |

## Verified dependencies

- [tmux attachment](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/dev-util/joetoolkit/joetoolkit/tmux-workflow#L180-L201)
  distinguishes bit 0 from all higher bits and retains the tmux exit code.
  Reporting-only errors can trigger termination. Preserve that distinction.
- [KWin helper](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/dev-util/joetoo-kwin/joetoo-kwin#L631-L660)
  compares the whole observed mask with expected 0 or 1. The CLI sources
  the header before defining its two wrappers. The proposed shared name
  avoids overriding either. Leave the released application intact.
- [KWin reset](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/dev-util/joetoo-kwin/joetoo-kwin#L2253-L2348)
  handles stop, archive, start and readiness independently. A reporting
  failure may change the final result without undoing successful actions.
  Test safe continuation with simulated state transitions.
- [Header demonstration](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/dev-util/script_header_joetoo/demonstrate_header#L1270-L1334)
  uses status-only and custom text calls with nonzero failure gates.

## Remaining compatibility work

The scan does not establish completeness for implicit status consumers.
Review direct and delayed status captures, conditionals, short-circuit
gates, errexit and final function commands. New text-failure detection
can turn 0 into 128 and 1 into 129 even in normal mode. Check invalid
arguments, positional defaults and duplicate diagnostics before adoption.
Separate live scripts from stubs, C++ namesakes and archives. Identify
which embedded crossbuild/initramfs copies ship and verify version
compatibility before release. Record demonstrated adaptation needs by path.
The scan provides no basis for a bulk retrofit.
