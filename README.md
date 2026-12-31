# Moon-Lander for Blood

`moon_lander` 0.2.0 provides a typed application host and request dispatch.
The [Moon-Lander Suite](https://github.com/moonrockz/moon-lander-suite)
owns the hosting model in `kb/hosting.md`, the portable requirements in
`kb/contracts.md` and the scenarios in `conformance/kit/hosting.feature`.
Use the revision in [suite.lock](conformance/suite.lock) for this binding.

The [Blood library](pkg/moon_lander) has no host capabilities or package
dependencies. Your application supplies the effects used by hooks and commands.

The [documentation site](https://moonrockz.github.io/moon-lander-blood/)
includes a quickstart, API guides and a summary of suite coverage. The
examples on the Hosting and Mediator pages run as part of the workspace
tests. See the [Blood Web build instructions](site/README.md) to run it locally.

## Find a capability

Install one package at `pkg/moon_lander`. Each public capability has a
namespace, a matching source directory and tests alongside its implementation.

| Namespace | Start here | Example |
| --- | --- | --- |
| [`moon_lander.hosting`](pkg/moon_lander/hosting) | `Host.new`, `Host.add`, `Host.run` | [Prepare and share state](examples/quickstart/hosting.blood) |
| [`moon_lander.mediator`](pkg/moon_lander/mediator) | `send`, `Middleware`, `Rejected` | [Reject before dispatch](examples/quickstart/mediator.blood) |

Use `blood map 'moon_lander.*' --sig` from the workspace to browse the API.
Narrow the pattern to `'moon_lander.hosting.*'` or `'moon_lander.mediator.*'`.
Add a namespace when its first capability ships. Keep shared requirements
and pending features in the suite.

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

## Run the example

The workspace pins Blood 0.0.28. Run these commands from the repository root
with mise available. The shell function lasts for the current session.

```sh
blood_local() { mise x github:anomalyco/blood@0.0.28 -- blood "$@"; }
blood_local check
blood_local test
blood_local lint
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
blood_local test --engine native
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
    version: "0.2.0"
    toolchain: "0.0.28"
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

Run `blood_local --frozen test` there, then `cd "$repo"` to return.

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

See [coverage and follow-up work](docs/coverage.md) for the exact suite cases
and current limits.
