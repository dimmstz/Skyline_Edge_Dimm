# UI copy and terminology

This project keeps the upstream emulator's established technical vocabulary while presenting concise, natural Brazilian Portuguese.

## Nintendo Switch system modes

| English term | pt-BR label | Usage |
|---|---|---|
| Docked Mode | Modo Docked (TV) | Setting that emulates the console connected to a TV/dock |
| Docked | modo Docked | Short status/description; do not translate as “console na base” |
| Handheld Mode | Modo portátil (Handheld) | Portable console mode |
| Handheld | modo portátil | Short status/description |

“Docked Mode” is the clearest English setting label. “Docked” alone is appropriate in compact status text. In pt-BR, retaining the established term in parentheses avoids ambiguity for users who follow emulator guides.

## Technical vocabulary

- Keep file names and identifiers unchanged: `prod.keys`, `title.keys`, `NCA`, `Vulkan`, `VFX`, `FPS`, `CPU`, `GPU`, `RAM`, `SAF`.
- Use “cache de shaders” consistently; avoid alternating between “cache”, “缓存” or “memória de shaders”.
- Use “quadros” in explanatory Portuguese text, while keeping “FPS” in compact metrics.
- Use “swapchain” where the Vulkan object is meant; explain its effect rather than promising a fixed FPS gain.
- Describe telemetry as measured only when it comes from a readable platform/driver counter. Show “N/D” when Android or the GPU driver does not expose a value.
- Preserve every Android format placeholder such as `%1$s` and `%1$d` exactly.

## Copy principles

1. Prefer short labels and complete, actionable descriptions.
2. Do not promise performance gains from settings that trade memory, latency, compatibility or thermal headroom.
3. Distinguish “not supported”, “not available” and “not measured”.
4. Use sentence case in labels and consistent punctuation in descriptions.
5. Do not translate code identifiers, file names, API names or established emulator mode names into misleading literal phrases.
