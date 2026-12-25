# DON'T FART – handoff

Roblox comedic horror game. The user writes Hungarian (answer in Hungarian); all in-game text is English.
The place is built directly in Roblox Studio (Studio MCP tools). The `.rbxlx` in `place/` is the source of truth;
files in `src/` are a readable copy, so editing them does not change the game by itself.

## Game
Gas fills up; hold E for a big fart, tap for a small one. Find 3 keys and escape while a monster hunts you.
One hit kills by default (workspace attribute MaxHits, [H] toggles 4). Food changes gas; plums make you soil yourself (cartoonish).
Lobby with map vote (House, Forest), AI or player monster, Fart Shop, monster skin shop, minigames, chill music.
Alt frees the mouse.

## Code
- ReplicatedStorage: MonsterRig, Maps, Catalog (modules); Survival and Lobby folders (remotes/bindables)
- ServerScriptService: HorrorServer, WorldServer, RoundServer
- StarterPlayerScripts: HorrorClient, Immersion, Atmosphere, Survival, LobbyClient, Scares
- workspace: HorrorHouse (includes Forest), Lobby (includes Decor)

## Not tested / open
- Player monster (needs a 2-player test), random scares, minigame rewards, escape/win, Alt toggle by key press
- DataStore saving of coins only works once published with API Services enabled
- MonsterMeshes.fbx not imported yet: File > Import 3D, keep mesh names; then check orientation and alignment
