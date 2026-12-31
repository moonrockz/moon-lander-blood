# Moon-Lander for Blood

`moon_lander` 0.1.0 sends a typed request through ordered middleware to one
handler. A policy can reject the request before any handler work. The caller
can catch `moon_lander.Rejected` separately from application failures.

The [library](pkg/moon_lander/mediator.blood) has no host capabilities or
package dependencies. Blood checks the context, request, reply and handler
effects at the call site. The application binds its handler in a typed function
such as [dispatch](examples/impact/main.blood). No registry is involved.

## Run the example

The workspace pins Blood 0.0.27. Run these commands from the repository root
with mise available. The shell function lasts for the current session.

```sh
blood_local() { mise x github:anomalyco/blood@0.0.27 -- blood "$@"; }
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
    version: "0.1.0"
    toolchain: "0.0.27"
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

priv fn quote(price: u32, parcel: Parcel) -> u64 fails { moon_lander.Rejected } {
    let policy: moon_lander.Middleware<u32, Parcel, u64> = .{
        before: .Some({ _, order =>
            if order.items == 0 { return .Some(moon_lander.Rejected { reason: "empty" }) }
            .None
        })
        after: .Some({ _, _, total => total = total + 2 })
    }
    moon_lander.send(price, parcel, [policy]) { rate, order => rate.to_u64() * order.items.to_u64() }?
}

test "three items plus shipping" {
    assert quote(4, Parcel { items: 3 })? == 14
    assert (try quote(4, Parcel { items: 0 })) == .Err(moon_lander.Rejected { reason: "empty" })
}
```

Run `blood_local --frozen test` there, then `cd "$repo"` to return.

## Dispatch rules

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
