# V1 0.1.4 maintenance — active handoff

**Task/authority:** maintainer opened `task_v1_0.1.4` on December 14, 2026
(EST); bounded corrective maintenance. See [scope](SCOPE.md).
Step 1.9 and 0.1.3 remain archived; V2 is unopened.

**Baseline and branch:** accepted production source 0.1.3, packaging 0.1.3-r1.
Branch `task/joetoo-kwin-v1-0.1.4-maintenance`; published M01/M03 and lint
checkpoint `5d62c7c2f67ac801b07a8d2ca199843a005bae36`. Earlier checkpoint
`1f87431` contains M01/M03 despite its commit-message M02 reference.

**Current authorized action:** approved M02-A/B/C/D candidate: existing
`j_msg` policy, private CLI/application append logs, generic and VNC
output routing, templates and documentation. Preserve actual child PID,
FD 9 closure, interactive PTY, VNC JSON and SSH/viewer ownership, RDP logs
and all broker/recovery contracts. No display-management changes; unified
logging remains deferred to V2. No privileged repair or new service.

**Latest evidence:** S01–S06 accepted using validator 1.0.28; renewed full
regression 1282 Python/180 JS. See [lint evidence](shellcheck-remediation-evidence-2026-12-14.md).
Read-only observations establish inherited generic application descriptors,
separate RDP logs, discarded VNC output, repeated display reconfiguration
and one RDP transport failure; initiating Qt event and VNC exit cause
remain unproved. See [M02 evidence](m02-diagnostic-routing-evidence-2026-12-15.md).
M02 candidate qualification pending until maintainer runs actual checks.

**Next actor:** maintainer preflights, reviews and applies only on PASS,
qualifies changed sources and complete regression, reports results, then
performs bounded native M01/M02/M03 qualification. See [task status](README.md)
and [architecture](../ARCHITECTURE.md). No further V1/V2 feature work,
protected-repository writes, commit/push, merge, release or fleet rollout
is authorized by this handoff alone.
