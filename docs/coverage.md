# Moon-Lander 0.1.0 coverage on Blood 0.0.28

## Demonstrated behavior

The [mediator tests](../pkg/moon_lander/mediator_tests.blood) implement three
examples from [the suite's messaging feature](https://github.com/moonrockz/moon-lander-suite/blob/d55936432beeacdf5d67e75aaa917d6f35f085a6/conformance/kit/messaging.feature).
The identifiers and scenario names match that revision. Run the native Blood
tests with `mise x github:anomalyco/blood@0.0.28 -- blood test -k '@case.j2.'`.
They need no sibling checkouts.

| Stable case ID | Scenario | Observation |
| --- | --- | --- |
| `@case.j2.reply` | Middleware transforms a contextual reply once | Hello and Ada yield `Hello Ada!` after one handler call. |
| `@case.j2.reject` | Rejection bypasses the handler | The reason is `closed` and the call count is zero. |
| `@case.j2.nested` | Two middleware layers surround one reply | The trace is `blue:outer,blue:inner,blue:handler,blue:inner-end,blue:outer-end` and the reply is `okIO`. |

Additional library tests cover the empty pipeline, first rejection and
preservation of typed handler failures. The [application tests](../examples/impact/main_tests.blood)
use an in-memory filesystem and captured streams to exercise help, invalid
arguments, missing or malformed data, ambiguous or unknown labels and both
report formats.

## Gaps

These are direct Blood tests for ML-2a. There is no Gherkin runner or suite
result exporter. The other 47 required IDs at that revision are outside this
slice. Settings and provenance, profiles, time limits, diagnostics, structured
logging, publication, cancellation, actors and eventing remain unimplemented.
The synchronous hooks support validation and successful reply edits. They do
not provide general recovery or cleanup.

The CLI fixture covers one level of dependency labels. RDF, IRIs, transitive
paths and source locations belong to the consuming product.

## Follow-up work

1. Exercise a real Mission Control adapter in its own repository, preserving
   its graph rules and CLI diagnostics.
2. Add automated comparison of supported IDs, scenario names and results with
   a pinned suite kit.
3. Start ML-1a with greeting defaults, explicit file selection and environment
   overrides, checking each winning source.
