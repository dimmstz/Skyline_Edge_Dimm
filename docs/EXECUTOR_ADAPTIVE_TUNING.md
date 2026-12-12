# Executor Adaptive Tuning — implementation plan

Base: `master` at `75f40de6553c2e73ed50301240991af4828f6158`.

## Safety contract

- Preserve the current rendering path and current defaults until device measurements prove a better setting.
- Do not raise executor slot count or flush threshold globally as a speculative FPS tweak.
- Keep Direct Memory Import, triple buffering, frame throttling, texture-memory policy, and shader cache independently configurable.
- Every adaptive decision must be bounded, reversible, and fall back to the existing setting if telemetry is unavailable.
- Keep per-game overrides separate from global defaults.

## Executor semantics verified in the pinned Strato source

- `executorSlotCountScale` is an exponent: queue capacity is `1U << scale`. Scale 4 means 16 slots; 5 means 32; 6 means 64.
- The command-record thread can grow its slot pool in pairs when a slot wait exceeds `GrowThresholdNs`, up to the configured capacity.
- `executorFlushThreshold` triggers a submission when the render-pass node count exceeds the configured threshold in the relevant subpass path. It is not a universal count of every command.
- The executor also waits on fence cycles and rotates command-record slots. Increasing queue capacity can increase outstanding work and memory pressure; increasing the flush threshold can increase batch size and latency.

## Proposed implementation phases

### Phase 1 — correctness and configuration consistency
- Audit Kotlin setting declarations, XML defaults, native setting registration, and profile application for every executor/memory/queue setting.
- Make defaults have one authoritative value and add regression tests for profile/default parity.
- Preserve the current runtime defaults in this phase.

### Phase 2 — low-overhead executor telemetry
Collect rolling counters/timers, with instrumentation disabled or sampled by default:
- slot acquisition wait time (p50/p95/max);
- active/available slot count and pool high-water mark;
- command-record duration;
- submitted nodes per batch and flush reason;
- fence wait duration;
- pending waiter queue depth;
- GPU busy/wait indicators where the Vulkan driver exposes reliable data.

Do not infer GPU utilization from unsupported vendor counters. Mark unavailable metrics as N/D.

### Phase 3 — bounded adaptive policy
- Adapt only after a sustained sample window, not per frame.
- Increase slot capacity only when slot-wait p95 is high and memory headroom is sufficient.
- Reduce capacity when memory pressure or thermal throttling is detected.
- Tune flush threshold only when batch/record/submit timings identify the bottleneck.
- Apply hysteresis and cooldown to avoid oscillation.
- Clamp to device-safe ranges and expose a manual override.
- Never change resolution, shader cache, DMI, or frame pacing as a side effect of executor tuning.

### Phase 4 — benchmark profiles
Initial candidates (not validated defaults):
| Profile | Slot scale | Capacity | Flush threshold |
|---|---:|---:|---:|
| Memory conservative | 2 | 4 | 128 |
| Balanced baseline | 4 | 16 | 256 |
| High queue experiment | 5 | 32 | 512 |
| Manual | user-selected | bounded | bounded |

These are test points only. Select final per-device defaults only after repeated runs with the same game, scene, resolution, driver, and thermal state.

## Other settings audit
- Verify and unify Kotlin/XML/native defaults for texture-memory reclamation.
- Keep triple buffering enabled and frame throttling enabled as baseline until pacing tests show a regression.
- Keep shader cache enabled.
- Keep Direct Memory Import as a per-game compatibility switch; do not force it globally for all titles.
- Keep maximum GPU clocks opt-in; validate thermal and battery impact.
- Verify mip LOD bias and anisotropy are clamped to Vulkan device limits and do not cause unnecessary texture work.

## CI/build improvements to validate separately
- Confirm ccache is actually configured for native compiler invocations and has a stable cache key.
- Avoid duplicate native builds for documentation-only/test-only changes, without skipping required release builds.
- Preserve independent Android package and native-core validation jobs.
- Do not remove clean steps until incremental-build correctness is demonstrated.

## Acceptance criteria
1. Existing stable APK still launches and loads games.
2. No regression in DMI compatibility, save states, shader/pipeline cache, or video playback.
3. Tests cover settings defaults, profile parity, bounds, hysteresis, missing telemetry, and fallback behavior.
4. Compare at least three repeated benchmark runs per profile; report FPS, 1% low, frametime p50/p95, memory peak, temperature, slot wait, and fence wait.
5. No profile becomes the default solely because its average FPS is higher in one run.

## Current branch status
This commit establishes the implementation contract and test matrix. Runtime behavior has not been changed yet; code changes must follow after tracing all settings paths and adding regression coverage.
