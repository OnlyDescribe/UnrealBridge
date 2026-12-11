# KeyGame fork

- Upstream: https://github.com/TornLux/UnrealBridge (`upstream/main`).
- Fork: https://github.com/OnlyDescribe/UnrealBridge (`origin`).
- `main` mirrors upstream. `ue5.9-adapt` carries project extensions and UE 5.9 compatibility fixes on baseline
  `ce73d4c5` (2026-12-06 refresh; branched from `ue5.8-adapt` `b4204124`).

## Retained extensions

- UI texture import, atomic WidgetTree batches and offscreen widget rendering.
- Imported animation-track repair, graph-node object paths and pawn mesh diagnostics.
- Explicit PIE window dimensions and measured viewport resizing.
- Focus-independent PIE gameplay mouse input, CLI support and release-on-teardown.
- Reflection manifest/wrapper tooling and preflight coverage for these APIs.
- UE 5.9 compatibility fixes: `FStateTreeCompilerLogMessage::Message` (`FText::ToString()`), `nullptr` outer for transient non-PIE test worlds, and `SkipPackage` expected-error guard in material parameter tests.

Mouse input and pawn mesh diagnostics use upstream's local-player world
selection. General/authority operations keep upstream's general PIE world
selection; do not collapse these two contracts. Upstream sticky-input identity
checks and endpoint preconditions must survive future integrations.

Generated build directories use upstream's ignore rules, extended to cover
DerivedDataCache. Do not commit Binaries, Intermediate or Saved output.

## Validation and updates

```powershell
python -m unittest discover -s tools -p 'test_*.py'
```

Build through the host project's normal KeyEditor command. Do not use the
upstream copy/sync deployment scripts in a vendored submodule checkout.
After reflection changes, regenerate the manifest and kwargs-only wrapper
with `tools/gen_manifest.py` against the newly built running host editor.
Offline regeneration of the wrapper alone does not verify reflected APIs.

Keep `main` free of project patches. Fetch and review upstream, then merge
upstream/main into ue5.9-adapt and run tests/build/runtime checks. Preserve
published history by default; replay commits only during an explicitly
authorized history cleanup, with a local recovery bundle. Publish the fork
first, then the host gitlink. Use an explicit
`--force-with-lease` only for a reviewed rewrite of a published adaptation
branch; never force-push upstream or the upstream-mirror `main`.
