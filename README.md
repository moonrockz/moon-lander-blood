# Moon-Lander for Blood

`moon_lander` 0.18.0 provides an application host, scoped dependencies, typed configuration,
request dispatch, notification publication, checkpointed event processing,
diagnostics and structured logging.
Optional packages add OPA Rego policy gating, process signals, supervised shutdown, deadlines, concurrent delivery, worker scopes, local actors, rolling log files and file-backed event processing.
The [Moon-Lander Suite](https://github.com/moonrockz/moon-lander-suite)
owns the hosting model in `kb/hosting.md`, the portable requirements in
`kb/contracts.md` and the scenarios in `conformance/kit/`.
Use the revision in [suite.lock](conformance/suite.lock) for this binding.

The [Blood library](pkg/moon_lander) grants itself no host capabilities.
It uses Blood's pure `toml` package. Your application supplies the effects
used by file loading, hooks, commands and log sinks.

The [documentation site](https://moonrockz.github.io/moon-lander-blood/)
includes a quickstart, tested guides and a summary of suite coverage.
Search the [API reference](https://moonrockz.github.io/moon-lander-blood/api/)
by symbol or namespace, or follow the [Blood Web build instructions](site/README.md)
to run the site locally.

## Find a capability

Install the core package at `pkg/moon_lander` for hosting, service lifetimes, configuration,
requests, ordered publication, eventing, diagnostics and logging. Add the optional
`pkg/moon_lander.tasks` package for supervision, deadlines, cancellation, concurrent publication, worker scopes, options reload and bounded log delivery.
Add `pkg/moon_lander.formats` for YAML and selection by file extension.
Add `pkg/moon_lander.persistence` for local journals and `moon_lander.tasks` for supervised consumers.
Use `pkg/moon_lander.sinks` for console and file writers.
Use `pkg/moon_lander.actors` for local workers, bounded queues, recovery and parallel gathers.
Use `pkg/moon_lander.policy` for pure OPA Rego authorization gates powered by
[rego.blood](https://github.com/moonrockz/rego.blood) with no host capabilities.
For interrupt and termination handling use `pkg/moon_lander.process` with
the core and tasks packages. Only the process driver needs a Process grant.

| Namespace | Start here | Example |
| --- | --- | --- |
| [`moon_lander.hosting`](pkg/moon_lander/hosting) | `Host.new`, `Host.add`, `Host.run` | [Prepare and share state](examples/quickstart/hosting.blood) |
| [`moon_lander.process`](pkg/moon_lander.process) | `options`, `supervise`, `Report.code`, `Report.log` | [Run a long-lived daemon](examples/daemon/main.blood) |
| [`moon_lander.services`](pkg/moon_lander/services) | `scoped`, `Failure` | [Supply a test provider](examples/quickstart/services.blood) |
| [`moon_lander.configuration`](pkg/moon_lander/configuration) | `load`, `resolve`, `merge`, `Snapshot.keys`, `Snapshot.bind` | [Bind server settings](examples/quickstart/configuration.blood) or [inspect an extension table](examples/layers/main.blood) |
| [`moon_lander.formats`](pkg/moon_lander.formats) | `document`, `yaml_layer` | [Combine YAML, JSON and typed flags](examples/settings/main.blood) |
| [`moon_lander.options`](pkg/moon_lander/options) | `Schema.bind`, `Schema.named`, `Options.get` | [Validate during host preparation](examples/settings/hosting_tests.blood) |
| [`moon_lander.mediator`](pkg/moon_lander/mediator) | `send`, `Middleware`, `Topic.publish` | [Send a request or publish a notification](examples/quickstart/mediator.blood) |
| [`moon_lander.policy`](pkg/moon_lander.policy) | `Gate.compile`, `Gate.enforce`, `authorize`, `from_error` | [Gate commands with Rego](examples/gate/main.blood) |
| [`moon_lander.diagnostics`](pkg/moon_lander/diagnostics) | `Code.parse`, `from_config`, `from_binding` | [Match a configuration failure](examples/quickstart/diagnostics.blood) |
| [`moon_lander.logging`](pkg/moon_lander/logging) | `Logger.write`, `Logger.report`, `Event.all_properties` | [Capture a build event](examples/quickstart/logging.blood) |
| [`moon_lander.sinks`](pkg/moon_lander.sinks) | `Console`, `File.rolling`, `FileLog` | [Drain a hosted logger](examples/logs/main.blood) |
| [`moon_lander.eventing`](pkg/moon_lander/eventing) | `append`, `Projection.step`, `Projection.snapshot`, `Reactor.drive` | [Fulfill an order](examples/quickstart/eventing.blood) or [replay payments](examples/receipts/main.blood) |
| [`moon_lander.persistence`](pkg/moon_lander.persistence) | `FileStore` with `moon_lander.tasks.follow` | [Recover a receipt ledger](examples/recovery/main.blood) |
| [`moon_lander.tasks`](pkg/moon_lander.tasks) | `supervise`, `run_workers`, `send`, `publish`, `publish_concurrent` | [Supervise workers](examples/jobs/supervised/main.blood), [share a ledger](examples/jobs/main.blood), [limit one subscriber](examples/builds/deadlines/main.blood) or [notify all concurrently](examples/builds/main.blood) |
| [`moon_lander.actors`](pkg/moon_lander.actors) | `System.run_with`, `Ref.ask_within`, `retry`, `gather_cancellable` | [Route jobs](examples/workers/main.blood) or [recover a worker](examples/workers/resilient/main.blood) |

Use `blood map 'moon_lander.*' --sig` from the workspace to browse the API.
Narrow the pattern to a namespace such as `'moon_lander.configuration.*'`.
Add a namespace when its first capability ships. Keep shared requirements
and pending features in the suite.

**Upgrading from 0.12.0** requires two new arms in exhaustive matches on
`moon_lander.hosting.Stage`. Handle `Worker(index)` and `Shutdown` for
supervised runs. The existing `Host.run` signature is unchanged.

**Upgrading from 0.1.0** is a source change. Prefix `Host`, `Run`, `Outcome`,
`Phase`, `Event`, `StopReason`, `Stage`, `Failure`, `RegistrationError` and
`HostError` with `moon_lander.hosting.` in place of `moon_lander.`. Move
`moon_lander.send`, `moon_lander.Middleware` and `moon_lander.Rejected` to
`moon_lander.mediator.`. The dependency name, path and method calls stay
the same. Upgrade the Git pin and lock file together with your call sites.

## Host a command in Blood

The [compare application](examples/impact/main.blood) uses
[Host](pkg/moon_lander/hosting/hosting.blood) to prepare a session, dispatch a typed
request and flush the finished report from an output service.

1. Create `moon_lander.hosting.Host.new<T>()`. Choose a type for registered services,
   such as an enum, or `()` for a single implementation. Register each with
   `host.add(name, value, phases)?`. Registration can fail with
   `RegistrationError.Invalid` or `RegistrationError.Duplicate`.
2. Call `host.run<T, S>` with four inline callbacks. The factory returns
   `Result<S, HostError>`. The observer receives the run and a lifetime
   event. The hook receives the run, service value and phase. The command
   receives the run. Both hook and command return `Result<(), HostError>`
   so the host can record a failure and continue cleanup.
3. Use `run.services` for the typed state, `run.on` for a noncapturing
   listener, `run.request_stop(.None)` to stop cooperatively or
   `run.set_exit_code(code)` to select a status without stopping.
4. Inspect `outcome.reason`, `outcome.failures` and `outcome.code` in the
   caller. Each failure identifies its stage. `outcome.services` returns
   the final state when preparation succeeded.

## Run the examples

The workspace pins Blood 0.0.30. Run these commands from the repository root
with mise available. The shell function lasts for the current session.

```sh
blood_local() { mise x github:anomalyco/blood@0.0.30 -- blood "$@"; }
blood_local pkg fetch
blood_local check
blood_local test
blood_local lint
```

### Give each worker a private batch and share one ledger

The [jobs app](examples/jobs/main.blood) uses Blood’s native dependency
injection. The consumer declares `needs { std.tasks.Tasks, Ledger }`. The
entry point supplies `std.tasks.PoolTasks` and `Ledger.Live` with `provide`.
The [tests](examples/jobs/main_tests.blood) supply a substitute layer to
the same consumer and verify that host shutdown sees the completed ledger.

```sh
BLOOD_THREADS=1 blood_local run jobs.main
BLOOD_THREADS=4 blood_local run jobs.main
```

Both runs post 6 units. Worker 0 adds 1 twice and worker 1 adds 2 twice.
Each worker releases its linear batch by posting its subtotal to a shared,
mutex-protected ledger. The scheduler width controls available parallelism.
Worker identity follows the task even if it changes threads.

| Dependency owner | Where to acquire | When to release |
| --- | --- | --- |
| Application | Provide a layer around one run or wrap `Host.run` in `moon_lander.services.scoped` | After the run and all its workers finish |
| Operation | Call `scoped` in the handler | When the invocation returns |
| Worker | Pass acquire, body and release to `moon_lander.tasks.run_workers` | When that worker finishes its batch |

`scoped` passes an exclusive borrow to the body and moves the dependency
into release. An acquisition error skips both. Nest scopes to release
dependents first. `Failure` identifies `Acquire`, `Body`, `Release` or
`Both` when work and release fail together. The core
[provider example](examples/quickstart/services.blood) needs no host grants.

For worker scopes add the [tasks package](#bound-a-request-or-an-ordered-publication)
with the Scheduler grant. Choose 1 through 64 workers. Each result retains
its zero-based input position. A worker that sees cancellation before
acquisition returns `Skipped`. Admitted workers return `Finished(result)`
and must cooperate with cancellation. A failed worker leaves its siblings
running. All workers join before the call returns.

### Supervise background workers until the command stops

The [supervised jobs app](examples/jobs/supervised/main.blood) starts two
consumers, waits for both to enter, then requests shutdown. The Stopping
observer reads the number of workers whose cleanup has finished.

```sh
BLOOD_THREADS=1 blood_local run jobs.supervised.main
BLOOD_THREADS=4 blood_local run jobs.supervised.main
```

Both runs print `2 workers joined before Stopping`.

Use `moon_lander.tasks.supervise` for workers whose lifetime follows a host.
Provide `std.tasks.PoolTasks` and a shareable `moon_lander.tasks.Worker`
layer. Each invocation of `run(index)` owns a zero-based worker index.
The command receives mutable prepared state. Workers access shared services
through their layer. The driver validates the worker count (1 through 64)
before preparation and admits work after the Started event.

| First observation | Effect |
| --- | --- |
| Worker returns `Done` | That worker retires. The command and siblings continue. |
| Command returns `Done` | Complete the run and cancel the workers. |
| Either returns `Stop(code)` | Request shutdown with the optional exit code. |
| Caller cancels the enclosing task scope | Request shutdown and propagate cancellation. |
| Either returns a `HostError` | Cancel the group and identify the command or failing worker in `outcome.failures`. |

Use cancellation-aware waits and return `Done` on an expected interruption.
A later error still affects the exit code. The first cause remains available
through `outcome.reason`.

Pass a checked `TimeLimit` as the grace period. The clock starts with the
first observed stop cause. Draining tasks, all shutdown hooks and the Stopped
event share that budget. Expiry interrupts cooperative waits and adds one
`Shutdown` failure. The driver attempts every eligible hook and joins all
work even if a non-interruptible operation delays return beyond the deadline.

### Stop a service with Ctrl+C or SIGTERM

Build the [daemon](examples/daemon/main.blood) and run the binary directly.
Wait for `ready`, then press Ctrl+C. The workers finish before the Stopping
event. The process prints a structured summary and exits with status 130.

```sh
blood_local --frozen build daemon.main --release -o ./daemon
DAEMON_HOST__SHUTDOWN_TIMEOUT=2s ./daemon
```

The [process check](examples/daemon/check.py) starts its own child processes,
sends SIGINT and SIGTERM and checks the exit status and event order at
scheduler widths 1 and 4. Run it with `python3 examples/daemon/check.py ./daemon`.

For a standalone app, add `.Process` and `.Scheduler` to its capabilities.
The example also needs `.Env` and `.Stdio`. Install all three packages at
the same Git revision and commit the generated lock file.

```sh
repo=https://github.com/moonrockz/moon-lander-blood.git
blood_local pkg add "$repo" --branch main --path pkg/moon_lander
blood_local pkg add "$repo" --branch main --path pkg/moon_lander.tasks --caps Scheduler
blood_local pkg add "$repo" --branch main --path pkg/moon_lander.process --caps Scheduler --caps Process
```

1. Pass a resolved snapshot and section name to `moon_lander.process.options`.
   Set `shutdown_timeout` to a positive time limit and `workers` to 1 through
   64 (default 1). The daemon supplies defaults of 2s and two workers.
   A binding error identifies the winning source before the host starts.
2. Call `moon_lander.process.supervise` on the main thread **before the
   first fork** so Linux workers inherit the signal mask. The calling thread
   owns the watcher. The host runs on the pool with shareable callbacks.
   For an embedded host use `tasks.supervise_until` with a fresh
   `std.tasks.CancelSource` and close the source afterwards.
3. Call `Event.log` from the observer and `Report.log` after return.
   The failure records identify the stage, kind and affected service or
   worker without copying application error text. The report retains the
   original failures for the caller.
4. Return `report.code()`. The first observed SIGINT selects 130 and SIGTERM
   selects 143, even if shutdown started for another reason. Inspect
   `report.host` for the original cause and status. Opening the watcher can
   fail before startup. Read and close failures appear in `report.errors`.

Try `DAEMON_HOST__SHUTDOWN_TIMEOUT=15ms ./daemon` and press Ctrl+C after
readiness. The short budget interrupts the simulated 250ms flush. The
report contains hook and shutdown failures and still returns 130.

### Resolve a greeting during host preparation

Run the [hello app](examples/hello/main.blood) from a clean checkout
without existing `HELLO_` variables.

```sh
blood_local run hello.main
blood_local run hello.main -- examples/hello/hello.toml
HELLO_GREETING__NAME=Ada blood_local run hello.main -- examples/hello/hello.toml
```

```text
Hello, world! (from defaults)
Hello, Grace! (from examples/hello/hello.toml)
Hello, Ada! (from HELLO_GREETING__NAME)
```

**Upgrading from 0.4.0.** Replace `configuration.load(options)` with a
call that passes the captured environment and a file reader. This keeps
host capabilities in your application. A package that only uses the
mediator or in-memory settings can check the entire dependency with
`caps: []`.

```blood
let settings = moon_lander.configuration.load(options, std.sys.Env.vars()) { path =>
    try std.sys.Fs.read(path)
}?
```

The caller needs `std.sys.Fs` and `std.sys.Env` for this example.
Supply inline TOML in `options.defaults`. By default, `<app>.toml` is optional. Setting
`options.file` selects a single required TOML file instead. Try
`blood_local run hello.main -- missing.toml` to see the host exit with
code 2 before the command runs.

For [in-memory resolution](examples/quickstart/configuration.blood),
call `resolve(options, primary, env)` with optional TOML contents and
name/value pairs. Both APIs return a snapshot. Use `lookup("server.port")`
for a dotted path or `at(["server", "port"])` for literal segments.
Each leaf has a `value` and a `source` of `Defaults`, `File(path)` or
`Environment(name)`. Missing leaves return `None`.

### Choose your own input order

Use `moon_lander.configuration.merge(app, layers, policy)` when the application
chooses the files or places command-line settings after environment overrides.
The [layers example](examples/layers/main.blood) combines system TOML, workspace
YAML, member TOML, captured variables and a final command-line override.
It prints the winning sources without exposing values.

```sh
blood_local run layers.main
```

```text
credential from member.toml
file.name from workspace.yaml
format from command line
namespace from system.toml
scale from TOOL_CODEGEN__AVRO__SCALE
```

Supply `Layer.Toml` with text and a source, `Layer.Parsed` with a decoded
`Value.Object` and a source, or `Layer.Environment` with name/value pairs.
Each layer takes precedence over earlier layers. Place an environment layer
wherever variables should apply. Explicit layers skip file and profile
discovery. Use `Source.Named("command line")` for an application-defined origin.
The example implements a custom YAML adapter for text-only mappings.
For typed documents, use the [settings example](examples/settings/main.blood).
The optional `moon_lander.formats.document(path, text)` selects TOML, JSON or
YAML by extension. Supply one YAML mapping with typed scalars, lists and
nested mappings. Duplicate keys, tags and anchors fail. Quoted numbers
stay text. Core also offers `Layer.json(source, text)` and
`Layer.argument("app.database.port", .Integer(81))?`. The application
reads files, parses arguments and chooses the layer order.

For an extension with unknown settings, call
`snapshot.keys(["codegen", "avro"])` to get sorted immediate keys or
`snapshot.value_at(["codegen", "avro"])` to copy the merged table.
An empty segment list selects the root. An explicit empty table has
`Some([])` keys. Missing paths and leaves have `None` keys. Use
`snapshot.at(["codegen", "avro", "file.name"])` for the value and source
of a literal key containing a dot.

The optional `MergePolicy` also works through `Options.policy` on `resolve`
and `load`. Exclusions apply before selector lookup and variable decoding.

- `ignored_names` matches full names without regard to ASCII case. Excluding
  `TOOL_WORKSPACE` leaves `TOOL_WORKSPACE__PORT` available.
- `ignored_prefixes` skips whole families such as `TOOL_LOG_`.
- `atomic` accepts a predicate on incoming tables below the document root.
  A match replaces the old subtree with a single setting. Application-defined
  atomic values retain their contents. Avoid logging complete snapshots.

### Use marked secret references

The suite adopts the syntax proposed in [Morphir #1231](https://github.com/finos/morphir/issues/1231).
In TOML, quote the marker key.

```toml
[database]
password = { "$env" = "DATABASE_PASSWORD" }
certificate = { "$file" = "/run/secrets/client.pem" }
token = { "$command" = ["credentials", "read", "database"] }
key = { "$keyring" = { service = "database", account = "app" } }
```

Each marked object is one unresolved leaf. The winning reference replaces
the entire earlier value. Use the same keys in JSON and YAML. Ordinary
`file`, `env`, `command` and `keyring` settings still merge normally.
Only root `$schema` is ignored. Other unknown dollar-prefixed keys, mixed
objects and invalid payloads fail before any later layer can hide them.

Bind the field as `moon_lander.configuration.SecretRef`. Supply a provider
to `resolve` only when the application needs the value. For instance, a
provider can allow just one variable.

```blood
let secret = database.password.resolve { request =>
    if request is .Env("DATABASE_PASSWORD") {
        std.sys.Env.var_non_empty("DATABASE_PASSWORD")
    } else { .None }
}?
```

No file, process, environment or keyring access occurs during binding.
The provider controls which requests it permits. Missing or empty values
fail with `Unavailable`. Display hides both reference and secret. Pass
`secret.expose()` only to the intended consumer and keep it out of logs.

**Upgrading from 0.16.0.** Reserve dollar-prefixed keys for the forms above.
Handle `Value.Secret` in exhaustive matches. Derived `Bind` implementations
generate the new `audit_section` method. Handwritten implementations must
supply it for aggregate checking.

**Upgrading from 0.10.0.** Include `Source.Named` and `Error.InvalidDocument`
in exhaustive matches. A decoded non-table root produces
`config.invalid-document`. For malformed TOML, `Error.InvalidToml` retains
the source, line and column. Parser text is omitted because it can contain
the setting value.

### Select a deployment and profiles

The [hello app](examples/hello/main.blood) opts into adjacent files with
`deployment: .Some(.{})` and `profiles: .Some(.{})` on its configuration
options. Each option is independent and defaults to `.None`. Existing
applications keep their ordinary settings keys until they opt in.

```sh
HELLO_ENVIRONMENT=Production blood_local run hello.main -- examples/hello/hello.toml
HELLO_ENVIRONMENT=Production HELLO_PROFILES=mission blood_local run hello.main -- examples/hello/hello.toml
HELLO_ENVIRONMENT=Production HELLO_PROFILES=mission HELLO_GREETING__NAME=Ada blood_local run hello.main -- examples/hello/hello.toml
```

| Winning layer | Greeting | Source |
| --- | --- | --- |
| Deployment | Katherine | [hello.Production.toml](examples/hello/hello.Production.toml) |
| Profile | Margaret | [hello.profile.launch.toml](examples/hello/hello.profile.launch.toml) |
| Environment override | Ada | `HELLO_GREETING__NAME` |

The [primary file](examples/hello/hello.toml) defines the group
`mission = ["launch"]` under `[profiles.groups]`. The active names are
`mission` and `launch`. The missing mission file leaves the group active.
Inspect `snapshot.profiles` for the selector, roots and active names,
`profiles.reason(name)` for membership and `snapshot.candidates` for
the paths requested and which ones loaded.

**File order.** Inline defaults load first, followed by the primary TOML
file. Only an existing `<app>.toml` enables adjacent files, including
when selected explicitly in another directory. Deployment loads before
profiles. Ordinary environment overrides apply last. Use the optional
fourth argument of `resolve` to supply adjacent path and TOML pairs
without filesystem access.

**Deployment.** An explicit `Deployment.name` wins over a nonempty
`<APP>_ENVIRONMENT` variable, then `Deployment.fallback`. Names preserve
case. Empty names, path separators, dots, colons, control characters,
`user` and `local` are rejected.

**Profiles.** Set `Profiles.selection` to `.Selected(["batch"])` for
explicit roots or leave it at `.Automatic`. Automatic selection uses
the first specified source in this order.

1. Comma-separated `<APP>_PROFILES`, with whitespace trimmed around names
2. `profiles.active` in the primary
3. `profiles.default` in the primary
4. `Profiles.fallback` in application code

The loader applies policy includes, then primary includes, then roots.
It expands each group before its members and keeps the last occurrence
of each name. Primary definitions replace matching policy groups. Names
match `[a-z][a-z0-9_-]{0,63}`. All groups must be acyclic, including
inactive ones. Limits are 64 groups, 64 members per group, 32 levels
and 128 distinct active names.

An explicit empty list keeps includes. A winning blank variable or
`.Disabled` suppresses includes and profile files while preserving the
deployment. Explicit roots mask malformed selector variables. Active
processing still validates every base control. Only the standard primary
may declare the reserved `profiles` table. Failures identify the source,
path and rule through `Error.Control`.

### Bind and validate settings

The [server example](examples/quickstart/configuration.blood) binds a section
by field name. The snapshot can also bind the root with an empty section path.

```blood
@derive(Copy, moon_lander.configuration.Bind)
priv struct Server {
    priv port: u16
    priv tls: bool = false
    priv shutdown_timeout: moon_lander.configuration.TimeLimit
}
```

Call `settings.bind<Server>("server")?` after loading the snapshot. Extra keys
are ignored. Missing fields use their declared defaults or fail with
`BindingError.Missing`. An invalid value fails decoding even if a default
exists. For example, a TOML port must be an integer. Built-in decoders cover
`str`, `bool`, `i64`, `u16`, `TimeLimit` and `SecretRef`. Derive `Bind` on
each nested record. Derive `moon_lander.configuration.Decode` on payload-free
enums for exact variant names. `Option<T>`, `Vec<T>` and `Map<str, T>`
accept elements implementing `Decode`. Map keys retain literal dots.
Use `settings.checked<Server>("server", .Reject, .Some(validate))` to
collect independent field errors and unexpected keys together.

Pass `.Some(validate)` as the second argument to check a decoded record.
The validator returns a vector of `Violation` values, each with a message
and relative field names. Name both fields when a range check fails.
`BindingError.Validation` preserves every violation with the full paths
and winning sources. Keep custom messages free of sensitive values.

The [hosted greeting](examples/hello/main.blood) fails preparation with
exit code 2 for a blank name. Try
`HELLO_GREETING__NAME=' ' blood_local run hello.main`. The diagnostic
identifies `greeting.name` and `HELLO_GREETING__NAME`.

Time limits accept descending hours, minutes, seconds and milliseconds
using short units or lowercase full names. `TimeLimit.parse("1m 30.5s")?`
yields 90500 milliseconds and renders as `1m30s500ms` with `canonical()`.
The valid range is 1 through 2147483647 whole milliseconds. Each part
must be exact. Parsing a duration does not schedule or enforce a deadline.

### Validate at startup and reload explicitly

Use `moon_lander.options.Schema<T>` from core to keep the section, unknown-key
policy and validator together. Call `schema.bind(snapshot)` during preparation
and pass the result of `options.get()` to a service only on success.
The [host test](examples/settings/hosting_tests.blood) supplies the record
through a Blood layer and checks that an invalid port prevents execution.

For a collection such as `db.primary` and `db.replica`, call `schema.named(snapshot)`
with section `db`. All children must pass. Select `names.get("replica")?`
or handle `MissingName`. Names must be nonempty and cannot contain dots.

Install core, formats and tasks at the same revision for the full example.
Grant Scheduler to the application and tasks, and Stdio to the application.

```sh
blood_local pkg add https://github.com/moonrockz/moon-lander-blood.git --branch main --path pkg/moon_lander
blood_local pkg add https://github.com/moonrockz/moon-lander-blood.git --branch main --path pkg/moon_lander.formats
blood_local pkg add https://github.com/moonrockz/moon-lander-blood.git --branch main --path pkg/moon_lander.tasks --caps Scheduler
```

From this checkout run `blood_local run settings.main`. It prints
`Port 81 -> 82 (revision 2)`. The first validated options start at
revision 1. Capture `monitor.snapshot()` once per operation. Rebuild the
layers and bind with the same schema before calling `reload` with the
observed revision. Parse failures stop before reload. Invalid candidates
and stale revisions preserve the active value and skip the callback.
Each successful call publishes atomically and invokes its callback outside
the lock. Concurrent callbacks can overlap. Use the revision to track
ordering. Call `close` after all users finish. The application triggers
reloads explicitly.

### Trace startup and diagnose a failed configuration

The [hello app](examples/hello/main.blood) opts into tracing with
`MOON_LANDER_TRACE=1`. Its sink writes to standard error. The greeting stays
on standard output.

```sh
MOON_LANDER_TRACE=1 blood_local run hello.main
MOON_LANDER_TRACE=1 blood_local run hello.main -- missing.toml
```

On success, the host observer calls `event.log(logger)` for each lifecycle
event. The sink sees `Host started`, `Host stopping` and `Host stopped`.
If the selected file is missing, preparation reports `config.file.missing`
and the app exits with code 2 before startup or command output.

Use `diagnostics.from_config` for loading errors and `diagnostics.from_binding`
for decoding and validation. Each failed rule retains its related field paths
and sources. `Logger.report` sends the diagnostic and treats its message
as literal text. Keep custom error messages free of sensitive values.

The [build example](examples/quickstart/logging.blood) captures events in
memory. Supply an inline sink to `Logger.write` to choose where events go
and how writes can fail. A logger defaults to Information. Check
`logger.enabled(level)` before computing expensive arguments.

Template holes like `{Target}` consume JSON values in order. Double braces
escape braces. Repeated holes display the first binding and retain each
supplied value. Unbound names stay literal. `event.property("Target")`
searches bindings only. `event.all_properties()` includes context first.

### Drain logs through shutdown

The [hosted logging example](examples/logs/main.blood) uses a one-slot
queue. The command below prints the started, stopping and stopped events.
Set `LOG_PATH` to select JSON Lines and keep the two newest archives
alongside the active file. Use a fresh directory for the example.

```sh
blood_local run logs.main
logs="$(mktemp -d)"
LOG_PATH="$logs/events.jsonl" blood_local run logs.main
cat "$logs/events.jsonl.2" "$logs/events.jsonl.1" "$logs/events.jsonl"
```

For a separate application, pin these packages to the same revision.
The example also grants its own package `Env` to select the destination.

```sh
url=https://github.com/moonrockz/moon-lander-blood.git
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.tasks --caps Scheduler
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.sinks --caps Fs --caps Stdio
```

Use `Filter.load(snapshot, "logging")` and then `filter.logger("app.db.read")`.
The most specific dot-separated prefix wins. With these settings,
`app.db.read` uses Error, `app.dbx` uses Debug and `apple` uses Warning.

```toml
[logging]
minimum = "Warning"

[logging.overrides]
app = "Debug"
"app.db" = "Error"
```

Choose a `moon_lander.logging.Writer` layer alongside `std.tasks.PoolTasks`.

| Layer | Behavior |
| --- | --- |
| `moon_lander.sinks.Console(.Err, .Text)` | Write a readable line to stderr. Use `.Out` for stdout. |
| `moon_lander.sinks.FileLog(file, .JsonLines)` | Append structured records with separate context and property arrays. |
| `moon_lander.tasks.MemoryLog` | Capture events and flush counts for tests. Read them through `LogCapture` inside the layer. |

Wrap the entire host run in `moon_lander.tasks.with_logging` and submit
events from the logger callback with `queue.submit(event)?`. The queue
holds 1 to 65,535 waiting events. Choose `.Wait` to wait for room or `.Reject`
to return `Full`. Handle admission failures at the call site. The writer
attempts accepted events in order, then flushes once. Check both the host
outcome in `session.result` and `session.report` for write and flush failures.

Use `File.plain(path)` for append-only output or `File.rolling(path, bytes, archives)`
for size-based rotation. Reserve the path and its numbered siblings for
one writer. The byte limit includes the newline. The newest archive ends
in `.1`. A single oversized record stays intact. The parent directory must
exist. Closing each record flushes application writes to the OS. The writer
does not request a durable disk sync.

### Publish a completed build

```sh
blood_local run builds.main
```

The [builds app](examples/builds/main.blood) prepares a structured logger,
publishes one `BuildCompleted` notification and waits for all three subscribers
before shutdown. Output order can vary.

```text
Built lander
Audit: lander completed
tests_passed 42
```

The app defines a shareable Blood service called `Audit`.
`main` provides `Audit.Console`. The [failure test](examples/builds/main_tests.blood)
provides `Audit.Offline` instead and verifies that reporting and metrics still
complete. The command exits with code 1 and identifies position 2.

### Limit one subscriber

```sh
blood_local run builds.deadlines.main
```

The [deadline example](examples/builds/deadlines/main.blood) gives audit a
50 ms limit. Its simulated delay is interrupted. Reporting still prints
`Built lander` on standard output. The app treats the optional audit timeout
as recoverable and prints `Subscriber 1 timed out after 50ms` on standard error.

### Split work across two actors

The [workers app](examples/workers/main.blood) records four job durations.
Each call to `pool.next()` advances one position, so the first worker gets
10 and 30 ms and the second gets 20 and 40 ms. Reads follow the same route.

```sh
blood_local run workers.main
```

```text
Worker 1: 40 ms
Worker 2: 60 ms
```

### Retry a read after a worker restart

The [price lookup](examples/workers/resilient/main.blood) simulates a
disconnection. The first read requests a restart. After the worker resets,
the client retries that read once and asks for a second price.

```sh
blood_local run workers.resilient.main
```

```text
Prices after recovery: 10, 20
```

### Recover from a failed checkpoint save

The [receipts app](examples/receipts/main.blood) processes two payments of
250 and 500 cents. Its first checkpoint save fails after the first receipt
has been issued. The app resumes at the last saved position and uses the
payment ID to recognize the replay.

```sh
blood_local run receipts.main
```

```text
2 receipts, 750 cents, checkpoint 2
```

### Gate requests with Rego policies

The [gate app](examples/gate/main.blood) compiles an OPA Rego policy and role
permissions table during host preparation, then enforces it in a
`moon_lander.mediator.Middleware` before commands reach the handler.

```sh
blood_local run gate.main
```

```text
allowed: compare
denied: command 'compare' is not permitted
```

`moon_lander.policy` requires no host capabilities (`caps: []`). Install both
packages at the same Git revision in a standalone application:

```sh
url=https://github.com/moonrockz/moon-lander-blood.git
rev="$(git ls-remote "$url" refs/heads/main | cut -f1)"
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.policy
```

- Use `Gate.compile` or `Gate.compile_modules` with `.with_data_json` and
  `.with_deny_query` to prepare a reusable policy once per host run.
- Register host-backed built-in functions with `Gate.compile_with_builtins` or
  `Gate.compile_modules_with_builtins`, supply a `CustomBuiltins` layer, and
  evaluate with `Gate.evaluate_with_builtins`, `Gate.check_with_builtins`,
  `Gate.query_with_builtins`, `Gate.enforce_with_builtins`, or
  `authorize_with_builtins`.
- Use `Gate.enforce` inside `Middleware.before` to fail closed on denials and
  evaluation errors, or call `authorize` to handle `mediator.Rejected` and
  `policy.Error` separately.
- Use `from_error` to map policy failures into checked `policy.*` diagnostics
  for structured logging.

### Compare direct dependents

```sh
blood_local run impact.main -- compare examples/impact/harbor Bot 'Human agent'
blood_local run impact.main -- compare examples/impact/harbor Bot 'Human agent' --json
```

```text
Bot
  -> First reply time  [shared]
Human agent
  -> First reply time  [shared]
  -> First human reply time
```

The [impact app](examples/impact) follows Mission Control's
`compare WORKSPACE LEFT RIGHT [--json]` command shape. It uses exact labels
and lists direct dependents from [dependencies.json](examples/impact/harbor/dependencies.json).
Text marks shared dependents. JSON returns both lists in request order.
The app owns parsing, file access and rendering. A Mission Control consumer
could supply its own workspace loader and graph traversal in the handler.

- Exit 0 returns a report or help on stdout.
- Exit 2 reports invalid arguments or policy rejection on stderr. Try
  `compare missing Bot --json` to see a missing right label rejected before I/O.
- Exit 1 covers workspace, lookup and output failures. Try
  `compare missing Bot 'Human agent'` to reach the file handler.

## Continuous integration

[Blood CI](.github/workflows/ci.yml) runs on pull requests and pushes to
`main`. You can also start it from the Actions tab. The Ubuntu job uses
the compiler pinned in [workspace.blood](workspace.blood) and the suite
revision in [suite.lock](conformance/suite.lock).

To reproduce the checks locally, use the `blood_local` function above and
a [suite checkout at the pinned revision](docs/coverage.md).

```sh
blood_local check
blood_local lint
BLOOD_THREADS=1 blood_local test --engine native
BLOOD_THREADS=4 blood_local test --engine native
blood_local test --release
python3 conformance/check.py ../moon-lander-suite
blood_local build impact.main --release -o /tmp/impact
/tmp/impact compare examples/impact/harbor Bot 'Human agent' --json
```

## Use the package elsewhere

Within a Blood workspace, list both packages as members and use a path
dependency as in the [impact manifest](examples/impact/package.blood).
For a standalone package, the following exercise installs the committed library
from a local Git checkout. Run it from this repository in the same shell.
The generated dependency and lock file refer to the local checkout.

```sh
repo="$(git rev-parse --show-toplevel)"
rev="$(git rev-parse HEAD)"
consumer="$(mktemp -d)"
cd "$consumer"
cat > package.blood <<'BLOOD'
Package {
    name: "shipping"
    version: "0.18.0"
    toolchain: "0.0.30"
    caps: []
}
BLOOD
blood_local pkg add "file://$repo" --rev "$rev" --path pkg/moon_lander
```

Save this as `shipping.blood` beside that manifest. The handler computes a
subtotal. The policy rejects empty parcels and adds shipping once on success.

```blood
namespace shipping

@derive(Copy)
priv struct Parcel { priv items: u32 }

priv fn quote(price: u32, parcel: Parcel) -> u64 fails { moon_lander.mediator.Rejected } {
    let policy: moon_lander.mediator.Middleware<u32, Parcel, u64> = .{
        before: .Some({ _, order =>
            if order.items == 0 { return .Some(moon_lander.mediator.Rejected { reason: "empty" }) }
            .None
        })
        after: .Some({ _, _, total => total = total + 2 })
    }
    moon_lander.mediator.send(price, parcel, [policy]) { rate, order => rate.to_u64() * order.items.to_u64() }?
}

test "three items plus shipping" {
    assert quote(4, Parcel { items: 3 })? == 14
    assert (try quote(4, Parcel { items: 0 })) == .Err(moon_lander.mediator.Rejected { reason: "empty" })
}
```

Run `blood_local --frozen check` and `blood_local --frozen test` there, then `cd "$repo"` to return.

## Dispatch a request in Blood

- `Middleware<C, Q, R>` borrows the context and request. Its optional
  `before` and `after` functions are noncapturing. Pass per-call data in
  the context.
- `send` checks layers in list order. The first rejection stops all later
  checks and skips the handler. An empty list goes straight to the handler.
- The inline callback runs once on acceptance. Its services must be available
  to the caller. Its failures propagate unchanged. Reserve `Rejected` for
  policy failures so the caller can distinguish them from handler errors.
- On success, `after` functions can mutate the owned reply in reverse order.
  They do not run on failure or rejection.
- Optional `cleanup` hooks run once per entered layer, innermost first, after
  any success hooks. A rejecting layer counts as entered. Later layers do not.

## Publish a notification in Blood

Define a `moon_lander.mediator.Topic<C, N, S, E>` with a context, notification,
subscriber type and error type. The [ordered example](examples/quickstart/mediator.blood)
uses strings to identify subscribers. The hosted example uses an enum.

- `topic.publish(context, event)` calls the inline delivery function once per
  registration in order, even after a failure. Each call returns `Result<(), E>`.
- `moon_lander.tasks.publish_concurrent(topic, context, event)` forks one scoped
  task per registration and joins every task. Shared inputs and services must
  be shareable. Each returned error must be portable across threads.
- Both return `.Ok(())` when all deliveries succeed or the topic is empty.
  Otherwise `PublishFailed` retains one-based positions and typed causes in
  registration order. Use `report.message()` for a summary that omits event
  and cause values.
- Optional `on_failure` middleware runs once on the publisher after all
  deliveries. It receives the context and complete report. Return `.Recovered`
  for success or `.Propagate` to return the report unchanged.
- The topic's optional `cleanup` hook runs once after publication, including
  on recovery or cancellation.

## Bound a request or an ordered publication

The optional tasks package uses Blood's native task scopes. The core package
still works without a scheduler. Choose the entry point by the behavior you need.

| Entry point | Budget | Outcome |
| --- | --- | --- |
| [`moon_lander.tasks.send`](examples/builds/deadlines/send_tests.blood) | Pass `.Some(limit)` or `.None` for the handler | Return the handler's `Result`. Rejection, `TimedOut` and `std.tasks.Cancelled` are separate Blood failures. |
| [`moon_lander.tasks.publish`](examples/builds/deadlines/main.blood) | Each `Subscription<S>` has an optional limit | Keep a local timeout at its one-based position and continue. `DeliveryError.Failed` retains the original application error. |
| [`moon_lander.tasks.publish_concurrent`](examples/builds/main.blood) | No local limits | Start subscribers concurrently and collect all results in registration order. |

For ordered publication use `Topic<C, N, Subscription<S>, DeliveryError<E>>`.
The delivery function receives the context, subscriber and notification and
returns `Result<(), E>`. Both `TimedOut.limit` on a send and
`DeliveryError.TimedOut(limit)` on a publication preserve the configured
`TimeLimit`.

Cancel the enclosing scope to stop a task-aware send or ordered publication.
The caller sees `std.tasks.Cancelled` even if an earlier subscriber failed.
Pending subscribers, success hooks and report recovery are skipped.
The [exit tests](pkg/moon_lander.tasks/exits_tests.blood) coordinate cancellation
with handler entry and check cleanup order.

Cancellation is cooperative. Use cancellation-aware operations such as
`std.tasks.sleep` and check for cancellation during CPU work. The caller
joins active work before cleanup. A worker that ignores cancellation can
delay return beyond the budget. The limit covers the handler, excluding
policy checks and cleanup.

### Install the optional scheduler

Include `.Scheduler` in the application capabilities. In a standalone app,
install both packages at the same revision and commit the resulting lock file.
If you already have the core package, use its revision for the second command.

```sh
url=https://github.com/moonrockz/moon-lander-blood.git
rev="$(git ls-remote "$url" refs/heads/main | cut -f1)"
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.tasks --caps Scheduler
```

Provide `std.tasks.PoolTasks` in the application or test. The core package
continues to work with `caps: []`. See the [workspace example](examples/builds/package.blood)
for the local dependency declarations.

## React to committed events

### Recover a projection after a crash

The [recovery app](examples/recovery/main.blood) submits two payments on every
run. A supervised worker totals them and commits the receipt count, total and
checkpoint together. To test a restart from this checkout, run

```sh
work="$(mktemp -d)"
blood_local --frozen build recovery.main --release -o "$work/recovery"
python3 examples/recovery/check.py "$work/recovery"
```

The [process test](examples/recovery/check.py) waits until the worker starts
payment b and kills it before the second commit. It checks the saved 250 cents
at position 1. The first restart delivers only b. The next restart delivers
nothing. Both print `2 receipts, 750 cents, checkpoint 2`. The test also
checks refusal of a truncated journal at scheduler widths 1 and 4.

To try the app manually, run `"$work/recovery" "$work/ledger.json"` twice.
The standalone example installs the [core and scheduler](#install-the-optional-scheduler)
and adds one more package at the same revision.

```sh
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.persistence --caps Fs
```

The app uses `.Fs`, `.Scheduler`, `.Env` and `.Stdio`. Provide
`moon_lander.persistence.FileStore(path)` for local storage. Substitute
`moon_lander.eventing.MemoryStore` for a fresh, capability-free journal
in [tests](examples/quickstart/eventing.blood). To implement another
`JournalStore`, load the opaque image and atomically compare and replace
it. Return `None` only for a new journal and `Conflict` for a stale image.

### Choose an event identity and consumer

- Call `moon_lander.eventing.append(stream, id, payload, correlation)`.
  Payloads and projection state implement `std.Json`. Repeating the same ID
  in the stream with identical encoded payload and correlation returns
  the original position. Changed content fails with `DuplicateId`.
- Use `read_after<T>(stream, position)` to read one record in order. Zero
  selects the first record. At the tail the result is `None`.
- Choose a stable `Projection { stream, consumer }`. Call `snapshot(initial)`
  to read the position, typed value, lag and dead letters together. A new
  consumer starts at zero. Keep codecs compatible across releases.
- Call `step<T, S>` to attempt one record. Return `Apply(next_state)`
  from the handler to commit. An append during delivery is preserved.
  A conflicting checkpoint update fails with `Storage(Conflict)`.
  Reload the latest snapshot before resuming.

**Delivery is at least once.** A failed commit or interruption may cause the
handler to run again. Only the journal's own state is committed with its
checkpoint. For external writes, use an idempotency key such as stream,
consumer and event ID in the destination.

### Handle retries, dead letters and shutdown

`Recovery {}` stops on failure with zero retries. Set `retries` to
`Some(Retries { limit, schedule })` for a bounded number of additional
attempts with capped `Backoff`. `Retry(code)` consumes available delays.
`Reject(code)` bypasses them. Use safe codes, since they can be stored.

Select `on_failure: .DeadLetter` to advance past a rejected or exhausted
record. Its ID, position, attempt count and reason are saved with the new
checkpoint while retaining the previous state. Retrieve the original record
with `read_after<T>(stream, letter.position - 1)`. Storage and codec failures
stop processing without quarantining an event.

Pass a wait callback that returns false on interruption, a cancellation
probe and an observer to `step`. Observations carry stream, consumer,
position, attempt, lag and activity, including retry delay in milliseconds.
The payload stays out of the observation. A successful commit reports the
remaining lag. A handler already running at cancellation can finish its
commit.

Inside a supervised `Worker`, use `moon_lander.tasks.follow` to provide the
scheduler waits and cancellation probe. It waits at the tail and reloads
after conflicting writes. The host joins the worker before stopping hooks.
Handlers and filesystem calls must return for shutdown to finish.

### File store limits

Use a stable file path in an existing trusted directory on a local filesystem.
Cooperating writers use Blood's sibling lock and synced atomic replacement.
A busy lock returns a conflict. Keep the lock file in place. FileStore reads
and replaces a complete versioned JSON image and retains all events. Use it
for small journals. Back up the file, keep it private and avoid editing or
reformatting it. Missing storage starts a new journal. Invalid images fail
closed. The process test covers abrupt process exit, without simulating
power loss.

### Drive an application-owned reactor

Use [`moon_lander.eventing`](pkg/moon_lander/eventing) from the core package.
The [standalone example](examples/quickstart/eventing.blood) works with
`caps: []`. Construct a `Reactor` with your application context and the
last saved position, using zero for a new projection.

Call `drive` with a signal and three callbacks. Each callback can use
the caller's effects and returns a typed result.

1. Read the first committed `Record<T>` after the given position, or
   return `None` at the current end. Positions must increase and may have gaps.
2. Deliver the payload with its `Link`. The source event ID becomes the
   cause. The optional correlation ID passes through unchanged.
3. Save the position. The reactor advances its checkpoint only after success.

The [hosted shipment test](pkg/moon_lander/eventing/reactor_tests.blood)
drives `.Start` during service startup, `.Wake` after committing an order
and `.Stop` in the shutdown hook. Each call runs synchronously until the
reader reports the end or a step fails. Quiesce producers before stopping.
A failed reactor is terminal. Start a fresh one from the stored checkpoint
and account for possible duplicate delivery if a save failed.

`Backoff.new(initial, maximum, multiplier)` takes two checked
`configuration.TimeLimit` values and a positive multiplier. Retry attempts
start at one. With 2 ms, 15 ms and a multiplier of 3, `delay_ms` returns
2, 6, 15 and 15 for the first four attempts. The application owns the
retry budget, waits and cancellation. The receipts example needs
`.Scheduler` for its retry waits and `.Stdio` for output.

## Run local actors

In a standalone application, add `.Scheduler` to the application capabilities
and install these two dependencies from the same revision. The example
[manifest](examples/workers/package.blood) also grants `.Stdio` for printing.
Commit the resulting lock file.

```sh
url=https://github.com/moonrockz/moon-lander-blood.git
rev="$(git ls-remote "$url" refs/heads/main | cut -f1)"
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander
blood_local pkg add "$url" --rev "$rev" --path pkg/moon_lander.actors --caps Scheduler
```

Provide `std.tasks.PoolTasks` and create a `moon_lander.actors.System` with
`System.new()`. Defer `system.close()` once for the lifetime of the system.
Pass `system.run` a nonempty list of initial states, a handler, a lifecycle
observer and a client. Each worker owns its state and handles one message at
a time. The observer receives `Started` and `Ended` with the same address.
Observers for different workers can run concurrently.

- Keep the reference from `pool.next()` for repeated calls to one worker.
  Each new selection advances the round-robin cursor, including stopped workers.
- `send` returns on acceptance. `ask` waits for its own reply behind earlier
  accepted messages. Returning `Continue` to an ask produces `NoReply`.
- Returning `Stop` closes that mailbox and releases pending asks with `Closed`.
  On normal client exit or a delivery error, remaining workers drain accepted
  messages and join before the run returns. Cancellation is cooperative.

### Bound the queue and the caller’s wait

`System.run` keeps unbounded mailboxes and disables restarts. To opt in,
pass `PoolOptions` after the initial states in `system.run_with`. The
[lookup example](examples/workers/resilient/main.blood) uses one waiting
slot and one restart per worker.

```blood
let options = moon_lander.actors.PoolOptions { capacity: .Some(1), restarts: .Some(plan) }
```

A capacity of 1 to 65,535 counts waiting messages per worker. Zero fails
before startup. When full, `send` waits for space and `try_send` returns
`Full` immediately. Both consume the message even on failure.

`ask_within(message, limit)` shares one `TimeLimit` across admission and
reply. A timeout before admission leaves the queue unchanged. Accepted
work can still complete after `TimedOut(limit)`. Its reply cannot reach
another ask. Treat the outcome of a timed-out write as unknown.

### Recover a worker or retry an operation

Return `Next.Restart` to request recovery. The worker waits one scheduled
delay, clones its original state and emits `Event.Restarted` with the same
address and a one-based attempt. It resumes its queue without replaying the
failed message. The triggering ask receives `DeliveryError.Restarted`.
Without a remaining delay, the worker closes with `RestartLimit`.
Applications with exhaustive matches should handle the new delivery,
startup and lifecycle variants.

Use `retry(plan, operation, retryable)` for operations safe to repeat.
Attempt one runs immediately. Each retryable failure consumes one delay
until success or exhaustion. The operation returns a typed result and
cancellation interrupts the wait. Each call uses its own copy of the plan.

### Schedule and gather work

Use `Schedule.exponential(first, maximum, count)` with two checked
`configuration.TimeLimit` values. `next_ms()` advances without sleeping.
`wait_next()` waits for the same delay and preserves the step on cancellation.
Both return `None` when exhausted. For independent work, `gather(count, width)`
passes a zero-based index to each branch and returns results in input order.
Use `gather_cancellable` to stop assigning work on cancellation, join active
branches and discard partial results. Branches must cooperate for a prompt exit.
Both functions accept widths from 1 through 64. The [integration test](examples/workers/main_tests.blood)
combines scheduled sends with concurrent asks.

See [coverage and follow-up work](docs/coverage.md) for the exact suite cases
and current limits.

## License

Moon-Lander for Blood is licensed under the [Apache License 2.0](LICENSE).
See [Artwork and licenses](site/README.md#artwork-and-licenses) for third-party
assets used by the documentation site.
