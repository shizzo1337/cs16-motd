# MOTD mouse/input diagnostics

This branch restores the diagnostic-only instrumentation for the MOTD mouse/focus issue. It does not change input routing, key destinations, mouse capture, or focus behavior.

## Enable engine diagnostics

Open the engine console and run:

```text
m_grab_debug 1
```

The CEF-side diagnostics in `cs16_cef_motd.patch` are throttled and are emitted while MOTD input is flowing.

## Reproduction

Use the previously identified failing sequence:

1. Enter spectator mode.
2. Open the server list.
3. Connect to another server.
4. When the MOTD appears, move the mouse and click inside it.

## Log markers

- `[mouse-debug] key_dest`: transitions between game/menu/console input destinations.
- `[mouse-debug] check`: requested active state, connection state, cursor visibility, engine mouse-active state, raw-input selection, and `m_ignore`.
- `[mouse-debug] IN_ActivateMouse` / `IN_DeactivateMouse`: engine mouse activation/deactivation calls.
- `[input-route] motion` / `button`: mouse motion and button events entering the engine input layer.
- `[mouse-debug] pfnLookEvent dispatch`: whether the engine dispatches look input for the current `key_dest`.
- `[motd-input] look`, `mouse`, `enqueue`, `event`: client-side MOTD input conversion and queueing.
- `[cef-input] dispatch`: delivery of queued input events to the CEF browser host.

## Reading the result

- Engine motion/button logs absent: investigate platform/SDL event acquisition before the client input layer.
- Engine events present, but `pfnLookEvent dispatch=0`: the engine is withholding look events because `key_dest` is not `key_game`.
- `dispatch=1` but no `[motd-input] look`: investigate the client DLL callback/bridge.
- `[motd-input] look` but no `[motd-input] enqueue`: investigate MOTD cursor/event generation.
- `[motd-input] enqueue` but no `[cef-input] dispatch`: investigate the browser input queue/pump.
- `[cef-input] dispatch` appears but the page does not react: investigate CEF focus, hit-testing, and page-side handling.

Save the complete console log from before connecting until after the failed MOTD interaction.

The diagnostic engine patch is built separately from the SteamUI base patch and is included in the generated `xash3d_steamui.patch`. Do not apply a behavioral fix until the failing boundary is visible in the log.
