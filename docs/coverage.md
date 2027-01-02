# Moon-Lander 0.18.0 coverage on Blood 0.0.30

## Verify the binding

The [suite](https://github.com/moonrockz/moon-lander-suite) owns the portable
requirements, terminology and expected traces. [suite.lock](../conformance/suite.lock)
records the suite commit and kit digest for this binding. The ordinary
Blood build and tests need no sibling checkout.

Run the following from the Blood repository to check the binding against
a suite checkout at the pinned revision. Python 3.10+, mise and Git are
required for the comparison.

```sh
python3 conformance/check.py ../moon-lander-suite
```

The check verifies the suite lock, requires a mapping for every required
case, runs the tagged native tests without cached verdicts, and compares
the complete set of IDs and scenario names. The tests implement assertions in Blood. This check does not interpret
Gherkin steps or establish parity with another language.

## Demonstrated behavior

| Test file | Suite cases |
| --- | --- |
| [Hosting](../pkg/moon_lander/hosting/hosting_tests.blood) | All eight `@case.host.*` examples in `hosting.feature` |
| [Process hosting](../pkg/moon_lander.process/process_tests.blood) | `@case.process.interrupt`, `@case.process.terminate`, `@case.process.settings` and `@case.process.logging` in `process.feature` |
| [Supervision](../pkg/moon_lander.tasks/supervision_tests.blood) | `@case.supervision.complete`, `@case.supervision.failure`, `@case.supervision.cancel` and `@case.supervision.budget` in `supervision.feature` |
| [Service lifetimes](../pkg/moon_lander/services/scope_tests.blood) | `@case.services.scopes`, `@case.services.partial`, `@case.services.cleanup` and `@case.services.substitute` in `services.feature` |
| [Worker dependencies](../pkg/moon_lander.tasks/workers_tests.blood) | `@case.services.workers` in `services.feature` |
| [Ordered layers](../pkg/moon_lander/configuration/layers_tests.blood) | All six `@case.layers.*` examples in `layers.feature` |
| [Configuration](../pkg/moon_lander/configuration/configuration_tests.blood) | All nine `@case.config.*` examples in `configuration.feature` |
| [Typed binding](../pkg/moon_lander/configuration/binding_tests.blood) | The nine original `@case.binding.*` examples in `binding.feature` |
| [Structured binding](../pkg/moon_lander/configuration/structured_tests.blood) | `@case.binding.nested` and `@case.binding.collect` in `options.feature` |
| [Documents and flags](../pkg/moon_lander.formats/formats_tests.blood) | `@case.formats.mixed` |
| [Secret references](../pkg/moon_lander/configuration/secrets_tests.blood) | `@case.secrets.ordinary`, `@case.secrets.replace`, `@case.secrets.invalid` |
| [Named options](../pkg/moon_lander/options/options_tests.blood) | `@case.options.named` |
| [Explicit reload](../pkg/moon_lander.tasks/options_tests.blood) | `@case.reload.commit` |
| [Time limits](../pkg/moon_lander/configuration/time_limit_tests.blood) | All five `@case.time-limits.*` examples in `time_limits.feature` |
| [Profiles](../pkg/moon_lander/configuration/profiles_tests.blood) | All six `@case.profiles.*` examples in `profiles.feature` |
| [Mediator](../pkg/moon_lander/mediator/mediator_tests.blood) | `@case.j2.reply`, `@case.j2.reject` and `@case.j2.nested` in `messaging.feature` |
| [Ordered publication](../pkg/moon_lander/mediator/publication_tests.blood) | `@case.j2.publish` and `@case.j2.immediate` in `messaging.feature` |
| [Concurrent publication](../pkg/moon_lander.tasks/publication_tests.blood) | `@case.j2.concurrent` in `messaging.feature` |
| [Deadlines and cancellation](../pkg/moon_lander.tasks/exits_tests.blood) | `@case.j2.local-limit`, `@case.j2.call-limit`, `@case.j2.cancel-send` and `@case.j2.cancel-publish` in `messaging.feature` |
| [Worker pools](../pkg/moon_lander.actors/system_tests.blood) | `@case.j2.counter`, `@case.j2.events` and `@case.j2.workers` in `messaging.feature` |
| [Gather and schedules](../pkg/moon_lander.actors/scheduling_tests.blood) | `@case.j2.gather` and `@case.j2.schedule` in `messaging.feature` |
| [Actor resilience](../pkg/moon_lander.actors/resilience_tests.blood) | `@case.resilience.full`, `@case.resilience.deadline`, `@case.resilience.restart`, `@case.resilience.retry` and `@case.resilience.gather` in `resilience.feature` |
| [Retry delays](../pkg/moon_lander/eventing/backoff_tests.blood) | `@case.j2.retry` in `messaging.feature` |
| [Journal](../pkg/moon_lander/eventing/journal_tests.blood) | `@case.journal.append`, `independent`, `retry`, `cancel`, `stop`, `dead` and `conflict` in `recovery.feature` |
| [File store](../pkg/moon_lander.persistence/file_tests.blood) | `@case.persistence.reopen` and `@case.persistence.corrupt` |
| [Supervised projection](../pkg/moon_lander.tasks/projection_tests.blood) | `@case.background.stop` |
| [Hosted fulfillment](../pkg/moon_lander/eventing/reactor_tests.blood) | `@case.j2.shipment` in `messaging.feature` |
| [Diagnostics](../pkg/moon_lander/diagnostics/diagnostics_tests.blood) | `@case.diagnostics.namespace` and `@case.diagnostics.invalid` in `observability.feature` |
| [Logging](../pkg/moon_lander/logging/logging_tests.blood) | `@case.logging.context` and `@case.logging.template` in `observability.feature` |
| [Filtering and layouts](../pkg/moon_lander/logging/layout_tests.blood) | `@case.logging.category` and `@case.logging.json` in `log_delivery.feature` |
| [Bounded log delivery](../pkg/moon_lander.tasks/logging_tests.blood) | `@case.delivery.full`, `@case.delivery.drain` and `@case.delivery.failure` in `log_delivery.feature` |
| [Log rotation](../pkg/moon_lander.sinks/sinks_tests.blood) | `@case.rotation.size` in `log_delivery.feature` |

The [hello tests](../examples/hello/main_tests.blood) cover successful
preparation and failure before command output. They check lifecycle order
and diagnostic codes on standard error with tracing enabled. They use
in-memory files, controlled variables and captured streams.

The [impact tests](../examples/impact/main_tests.blood) use an in-memory
filesystem and captured streams to exercise the hosted CLI, including help,
bad arguments, missing or malformed data, ambiguous or unknown labels and
both report formats.

The [builds tests](../examples/builds/main_tests.blood) inject a failing
audit service and verify that the other two subscribers still complete.
The concurrent suite test uses two latches to require overlap between the
first and third subscribers. A timeout guards against a stalled test.
The assertions compare delivery and error positions independently of timing.

The exit tests block a handler with a cancellation-aware sleep. A latch
confirms entry before the caller cancels its scope. Tests check the original
50 ms budget, cleanup traces and whether the next subscriber ran. CI also
installs the optional package into a standalone [builds app](../examples/builds)
and runs its [deadline examples](../examples/builds/deadlines).

The [workers app](../examples/workers) runs from a standalone Git install
in CI. Its tests send scheduled updates and gather four concurrent replies.
The gather case uses two latches so each branch needs the other to make
progress. The schedule case checks the exact sequence without relying on
wall-clock timing. Separate tests cover cancellation, client failure,
stopped mailboxes, missing replies and fresh addresses across runs.

The [resilient lookup](../examples/workers/resilient/main.blood) exercises a
one-slot queue and retries a read only after a confirmed restart. Latches
keep a handler busy to test both admission and reply deadlines. Other tests
cancel blocked sends, recovery delays, retry waits and active gathers.

All 106 required cases in the pinned suite pass. The shipment test checks
the checkpoint after the wake and again when the host reports it has stopped.
Additional [replay tests](../pkg/moon_lander/eventing/replay_tests.blood)
cover non-contiguous positions, restart after a failed save, malformed
records, terminal failures and a failed drain during shutdown.
The [receipts app](../examples/receipts) demonstrates duplicate detection,
bounded retries and cancellation using in-memory state.

The [recovery app](../examples/recovery) uses a separate application package
and a real file. Its [process test](../examples/recovery/check.py) kills the
release executable during payment b. At scheduler widths 1 and 4, it checks
the intermediate state, delivery IDs and totals across two restarts, then
verifies a truncated file survives a rejected append. The file provider
tests use Blood’s memory filesystem. Additional tests race two consumers,
interrupt a retry and simulate failed state and dead-letter writes.

### Blood concurrency evidence

Native CI runs the full test set with `BLOOD_THREADS=1` and `BLOOD_THREADS=4`.
At widths above one, two workers rendezvous at a latch and the test checks
that their native thread IDs differ. Width one limits scheduler parallelism.
It makes no guarantee about OS thread affinity. Separate tests exercise
pre-cancelled admission, interruption during work, cleanup with a cancellation
checkpoint and independent failures in index order.

The [jobs consumer](../examples/jobs) installs both packages from Git in CI.
Its tests check layer substitution, fresh application state and the ledger
visible to the host during shutdown. Its release executable checks the same
total at both scheduler widths.

The [supervised jobs app](../examples/jobs/supervised/main.blood) uses the
same standalone install. At both widths its Stopping observer sees two
completed worker cleanups. Additional tests interrupt a sleeping Stop hook,
check that the next hook runs, preserve the first requested code, retain a
late command error and reject invalid worker counts before preparation.

### Log delivery evidence

The [logging app](../examples/logs) installs core, tasks and sinks from the
same Git revision in CI. Its release executable writes to the console and
reopens a real log path at widths 1 and 4. The check reads three JSON records
in archive order and checks that the final event reached the active file.
Native tests stall a writer to fill the queue, cancel a waiting producer,
verify all 64 concurrent submissions arrive once, and inject both a write
and a flush failure. In-memory file tests cover exact fits, UTF-8 byte counts
and oversized records.

### Native process evidence

The [daemon check](../examples/daemon/check.py) sends real SIGINT and SIGTERM
to a release binary at scheduler widths 1 and 4. It checks worker cleanup
before Stopping, termination after a command failure, budget exhaustion,
exit codes and rejection of invalid configuration before readiness.
CI builds this consumer from a standalone Git installation on Ubuntu.
In-memory signal tests cover multiple signals, watcher disposal and
independent read and close errors.

## Gaps

The synchronous host accepts
ASCII service identifiers, using a letter first and letters, digits,
underscores, hyphens and dots thereafter. It rejects trailing dots, reserved
device names and names over 128 bytes. Unicode service names remain outside
this driver. The optional tasks package adds supervision and a cooperative
shutdown deadline. The process package handles interrupt and termination
at the application boundary. Install its watcher before spawning threads
on Linux. Windows console behavior and other signals are unverified.
The application supplies argument parsing and preparation.
`run_workers` runs bounded batches. Use `supervise` for a command with background workers. An admitted worker that ignores cancellation
can delay return indefinitely. Shared state needs a shareable provider and
synchronization where appropriate.

Configuration supports inline defaults, a primary TOML file, adjacent
deployment and profile TOML files and prefixed environment variables.
Discovery is opt-in and confined to the primary directory. Explicit layers also support JSON, typed flags and the optional
[formats package](../pkg/moon_lander.formats) for YAML. YAML supports a
single mapping without tags or anchors, up to 128 levels deep. Workspace
search remains application-owned. Environment paths accept up to 128
segments. App names use ASCII letters, digits, underscores and hyphens.

Derived binding supports non-generic named records and fieldless enums.
Optional, list and map elements need a `Decode` implementation. The first
invalid item stops decoding its collection. Use `checked` for independent
field errors and unknown keys. Secret providers and reload triggers
belong to the application. The [settings app](../examples/settings)
demonstrates validation before host admission and manual reload.
The monitor accepts one validated value per revision. Reuse the same schema
on every update. No filesystem watcher or provider execution is implicit.

Time limits parse to whole milliseconds. The tasks package enforces handler
and ordered subscriber limits. Supervised shutdown uses one separate grace
period. It cannot forcibly terminate blocked native calls. Workers run once
per host invocation without automatic restarts.

Diagnostics cover checked codes, messages and field locations. Suppression
rules and bounded collections remain open. Core logging remains synchronous.
A task session bounds waiting events by count. MemoryLog retains every
event for the layer lifetime. A stalled writer can delay shutdown indefinitely.
Each file destination requires one owner and a trusted directory. Archive
renames are separate operations. Concurrent process writers, crash-safe
rotation and durable disk synchronization remain outside this version.

The application provides the native Blood pool. Deadline expiry requests
cooperative cancellation and joins the worker. Non-interruptible calls can
delay cleanup. WebAssembly execution and inline schedulers are unverified.
Concurrent publication uses one scoped task per subscriber. Local deadlines
and cancellation that bypasses aggregation apply to ordered `tasks.publish`.

Actors run locally with the native pool. Inline schedulers cannot run the
client and workers concurrently. Mailboxes are scoped to one run. Capacity and
restart schedules are optional. Recovery handles explicit `Next.Restart`
requests and resets in-memory state. Runtime traps, process failures and
remote transport remain outside this model. Ask deadlines are cooperative
and can leave accepted work in progress. The original `gather` completes
all indices. `gather_cancellable` joins active branches before returning.

`Reactor.drive` drains synchronously over application-owned storage. Its
delivery and checkpoint callbacks are separate. `Projection.step` commits
journal state and progress together. External effects can repeat. The tasks
driver polls cooperatively and may redeliver on contention. Retry counts
apply to one delivery and reset on restart. Dead letters require explicit
inspection. FileStore retains full history and rewrites the complete image,
so it targets small local streams. This release tests process interruption on
a local filesystem. Power-loss resilience and distributed writers are unverified.

The impact fixture covers direct dependency labels
only. RDF and graph traversal belong to the consuming product.

## Follow-up work

1. Preserve typed application errors through the host and allow applications
   to map usage and configuration errors to their own exit codes. Mission Control
   currently keeps a separate typed problem and translates status 2 to 1.
2. Measure contention and memory use under sustained mailbox pressure.
3. Evaluate journal compaction, schema migration and a transactional database provider.
