# MinehutCharms (Paper 1.21.11)

## Build the jar (no Java needed locally)
1. Create a GitHub repo, upload this whole folder, push.
2. Actions tab -> "Build plugin" -> download the `MinehutCharms` artifact (MinehutCharms.jar).
   Or locally: `mvn package` (JDK 21) -> target/MinehutCharms.jar

## Resource pack
Upload out/CharmsResourcePack.zip somewhere with a DIRECT download link, then put the link + SHA-1
in plugins/MinehutCharms/config.yml (resource-pack.url / sha1). Players get it on join.
If the client says the pack is incompatible, change the 3 numbers in pack.mcmeta (via make_pack.py) to the
pack format of your game version.

## How it plays
- Equip: hold a charm and press F (moves it to the offhand). Remove it from the offhand via your inventory.
- F = ability 1, Shift+F = ability 2 (charms with one ability use it for both).
- Admin: /charm list, /charm give <player> <id|all> [--force], /charm reset <id>
- Players: /ally add|remove|list <player>  (abilities heal allies and skip them; scoreboard teams also count)

Tuning: every charm is one line in CharmRegistry.java. Re-run `python3 make_pack.py` after changing colours.

## GitHub Actions outputs
- `MinehutCharms-Plugin`: the compiled `MinehutCharms.jar`.
- `CharmsResourcePack`: the generated `CharmsResourcePack.zip`.

The workflow runs `make_pack.py` before building the Paper plugin. Both downloads appear under the same successful Actions run.
