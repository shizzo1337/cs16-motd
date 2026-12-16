# MOTD mouse/input diagnostics

This branch keeps the MOTD input diagnostics and adds a focused fix for reopening the embedded MOTD after reconnecting. The fix explicitly returns the engine input destination to `key_game` whenever the CEF MOTD is shown.

## What the fix changes

`Chrome::ShowMotd()` previously opened/reset the MOTD input state without changing the engine key destination. Xash3D dispatches `IN_ClientLookEvent()` and client mouse-button events only while `key_dest == key_game`; if a previous menu left `key_dest == key_menu`, the MOTD was visible but received no mouse input.

The client now calls the new `pfnSetKeyDestGame` engine callback after opening the MOTD input state. The callback delegates to `Key_SetKeyDest(key_game)`, so the normal engine transition also reactivates mouse input. Closing the MOTD leaves the game in `key_game`, which is the expected state after dismissing an in-game server MOTD.

The callback is appended to the engine/client function table and is built into both sides by the patch workflows. `main` is not modified.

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

Save the complete console log from before connecting until after the MOTD interaction. After rebuilding, the successful second opening should show a transition to `key_dest=1`, `IN_ActivateMouse`, `mouseactive=1`, followed by `[motd-input] look` and `[cef-input] dispatch` when the mouse moves.
