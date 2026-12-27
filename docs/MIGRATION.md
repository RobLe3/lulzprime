# Upgrade and rollback rehearsal

**Scope:** tested development path, not a 1.0 support promise. The core
works without optional data. Every data profile is a separate choice.

| Reader | Classic and OMPC | offset8 | wheel32 | sparse10 |
|---|---|---|---|---|
| 0.2.0 and 0.2.1.dev0 | Yes | No index API | No index API | No index API |
| 0.3.0.dev0 | Yes | LPXI 1 | Reject | Reject |
| 0.4.0.dev0 | Yes | LPXI 1 | LPXI 1 | Reject |
| 0.5.0.dev0 and 0.5.0.dev1 | Yes | LPXI 1 | LPXI 1 | LPXI 1 |

A reader accepts only the exact profiles and digests listed in the [index
contract](INDEX.md). A matching file extension, header or CRC alone is
insufficient. These releases do not read LPB1 research data. The optional
data wheels are independent of core version numbers.

## Upgrade without losing a working setup

1. Keep the known-good environment, exact wheels, original data files,
   trusted digests and any custom runtime configuration. Record the active
   Python version, platform, core version and profile before changing
   anything. Keep these records outside the checkout.
2. Install the new core in a separate environment. With a matching wheel,
   run `python -I -m pip install --no-index --no-deps /path/to/core.whl`
   using that environment's interpreter and the actual wheel filename.
   Check `python -I -m lulzprime resolve 10` returns 29 without any data.
3. For each profile you need, try the old verified data by explicit path.
   If a new profile is required, stage it separately. Do not write to the
   active file. An interrupted or damaged staging write must not become
   the live table. Follow the [profile instructions](INDEX.md).
4. Exercise a known answer, the last rank, an uncovered request, duplicates,
   the real workload and seeded simulation. Verify the approved data with
   `python -I tools/verify_ranks.py PROFILE FILE` from the checkout. This
   independent offline sieve uses more memory than the supported reader.
5. Switch only after validation. Close all old handles before removing
   anything. Retain the old environment and files through the rollback
   window. Installing into the active environment does not give atomic
   replacement of the Python interpreter, dependencies and data.

## If validation or lookup fails

- Stop using the affected handle. Record the failing request, profile,
  version, error, platform and file digest. Do not trust a modified
  manifest or retry with a weaker integrity check.
- Use the earlier environment and retained verified file, or deliberately
  call `lulzprime.resolve` or `lulzprime.resolve_many`. Classic lookup can
  be slow. The index's classic miss option handles only valid ranks above
  coverage; it cannot repair a failed open.
- In the disposable environment, uninstall only the affected data package.
  The other profiles and core should still work. Going back to 0.2.x also
  requires removing index calls from the application. No native companion
  has been adopted, so there is no companion uninstall to certify.
- Replay the failing case and full parity with a known-good file before
  re-enabling an index. Do not delete the previous verified data or overwrite
  production during a rehearsal.

## Reproduce the test

Use the full Git history of these development branches. From a trusted
checkout with build, setuptools and wheel available, run:

```sh
parent=$(mktemp -d)
PYTHON=python3 bash tools/rehearse.sh "$parent/lulzprime-recovery"
```

The [builder](../tools/rehearse.sh) exports selected files from 0.2.0,
the verified 0.3.0 and 0.4.0 development commits, and the target HEAD.
It builds data using each introducing reader's own recipe. The
[rehearsal](../tools/rehearse_recovery.py) creates its own environment.
It compares the eleven classic signatures, representative answers, boolean
rank semantics and a seeded simulation at each upgrade and downgrade.
It tests the earlier installed profiles with newer readers, then attempts
partial, incompatible and damaged staging copies with classic fallback
explicitly enabled. It reopens the retained bytes, checks all 26 million
rank answers, downgrades the core with newer data installed, upgrades again
and removes each package independently. Wheels are hashed before and after.

The test uses pip without an index and rejects attempted network calls
in the runtime probes. This is not a network sandbox. It simulates an
interrupted data write, not power loss, package-manager recovery, application
state restoration or a rollback of a published release. All outputs stay
in the specified private directory for review.
