---
name: roblox-security
description: Use in Operation Core when adding or reviewing RemoteEvents/RemoteFunctions, DataStore saving, currency/tokens (Brass, Gold), forge or shop purchases, skin spins, developer products, or anything a cheating client could abuse.
---

# Security and data review (Operation Core)

## Trust boundary
- Server owns: combat damage and cooldowns (CombatServer), Brass/Gold (`ServerStorage.SkinWallet`, owned by SkinSpinServer), forge/shop results (ForgeServer), skins, drill rewards and ladder records (ProvingServer).
- Client owns: input, camera, HUD, local effects. It may request, never decide.
- Existing remotes live under `ReplicatedStorage` (Combat, Forge, SkinSpin, Proving, Chapter). Find their handlers with `script_grep` for `OnServerEvent` / `OnServerInvoke`.

## Every remote handler must check
1. Argument types and allowed values (whitelist strings like move names or modes).
2. Ranges and counts (no negative or huge amounts).
3. Ownership and state (the player owns the item, is in the right room, the drill is theirs).
4. Cooldown or rate limit per player (a `last[player]` timestamp is enough).
5. Business rules on the server: prices, rewards, rarity rolls and cooldowns come from config modules, never from the client.
- Prefer RemoteEvents. Use a RemoteFunction only for a real request/response; never invoke the client from the server.

## DataStores
- Stores: TheCoreStory, TheCoreForge_v1, TheCoreSkinSpin, TheCoreLadder_v1 (ordered). Studio skips saving (`RunService:IsStudio()`), so behaviour is only proven in a live server.
- Versioned schema, safe defaults for missing fields, validate after load.
- `pcall` every call; retry with backoff on failure; save on leave, on `BindToClose`, and on a timer, not on every change.
- Session locking must survive rejoin and a mid-spin disconnect (10x spin, merge, bulk grind).
- Duplicates refund 60% in the paid token; pity is one shared counter; never reveal rarity before the reveal.

## Monetization
- Gold developer products: grant only inside `MarketplaceService.ProcessReceipt`, record the receipt ID, return `PurchaseGranted` only after the save succeeds.
- Product IDs live in `SkinSpin.Config` (currently 0 — not live).

## Report format
1. Findings by severity, each with `file:line`.
2. The exploit path in one or two sentences.
3. The smallest safe fix.
4. What to test: Studio playtest steps, plus anything that needs a live server.
