# Moon-Lander 0.2.0 coverage on Blood 0.0.28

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

The check verifies the suite lock, runs the tagged native tests without
cached verdicts, and compares the complete set of supported IDs and scenario
names. The tests implement assertions in Blood. This check does not interpret
Gherkin steps or establish parity with another language.

## Demonstrated behavior

| Test file | Suite cases |
| --- | --- |
| [Hosting](../pkg/moon_lander/hosting/hosting_tests.blood) | All eight `@case.host.*` examples in `hosting.feature` |
| [Mediator](../pkg/moon_lander/mediator/mediator_tests.blood) | `@case.j2.reply`, `@case.j2.reject` and `@case.j2.nested` in `messaging.feature` |

The [impact tests](../examples/impact/main_tests.blood) use an in-memory
filesystem and captured streams to exercise the hosted CLI, including help,
bad arguments, missing or malformed data, ambiguous or unknown labels and
both report formats.

## Gaps

The binding covers 11 of 58 shared cases. The synchronous host accepts
ASCII service identifiers, using a letter first and letters, digits,
underscores, hyphens and dots thereafter. It rejects trailing dots, reserved
device names and names over 128 bytes. Unicode service names, process
signals, task supervision and shutdown deadlines remain outside this driver.
The application supplies argument parsing and preparation.

The other 47 cases cover configuration, profiles, time limits, diagnostics,
logging, publication, cancellation, actors and eventing. The impact fixture
covers direct dependency labels only. RDF and graph traversal belong to
the consuming product.

## Follow-up work

1. Exercise a real Mission Control adapter in its own repository.
2. Qualify runtime-specific hosting capabilities against further suite examples.
3. Start ML-1a with greeting defaults, explicit file selection and environment
   overrides, checking each winning source.
