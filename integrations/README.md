# CLI-Anything — Invisible Solutions

Upstream: https://github.com/HKUDS/CLI-Anything

## Scope
Phase 1 integrates CLI-Hub discovery with a native OpenJarvis tool, without installing heavyweight applications or enabling arbitrary shell execution. The bridge can report installed adapters, list/search the upstream registry, inspect approved applications and inspect help for installed adapters. No actual editing/rendering is enabled yet.

## Runtime setup (administrator only)
From the directory containing the bridge, in the same Python environment used by OpenJarvis:
```sh
python -m pip install cli-anything-hub==0.2.0
python cli_anything_bridge.py status
python cli_anything_bridge.py info blender
```
For the native tool, import `cli_anything_bridge` before initializing the agent and add `cli_anything` to its existing enabled tools list. Do not replace unrelated tools. The bridge must be on the Python import path and the environment's bin directory must be on PATH.

## Render
The existing blueprint deploys directly from open-jarvis/OpenJarvis and has auto-deploy disabled. This branch does not alter that blueprint. A tested runtime import and tool registration in the actual deployment is required before enabling the bridge in production. Render Free cannot operate desktop applications on the owner's devices; those require a separately authorized runner with the apps installed. Do not expose an unauthenticated command endpoint.

## Acceptance
Run the unit tests, install the pinned Hub in an isolated environment, verify status and registry queries, register the tool and verify discovery in a real OpenJarvis session. Only after that, add a per-app allowlist of narrowly scoped write operations with explicit output directories and review. Do not claim editing/rendering support before end-to-end tests. No paid services enabled.
