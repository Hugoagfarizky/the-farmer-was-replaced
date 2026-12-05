# The Farmer Was Replaced

My code for the programming game [The Farmer Was Replaced](https://store.steampowered.com/app/2060160/) and its DLC, **The Miner Was Replaced**. I started from scratch with farming, then moved on to mining.

This is not an official project and is not affiliated with the game's developers.

## Repository contents

- `farming/`: farming code
- `mining/progress_achievement/`: my mining journey from the first dig to the last achievement, one achievement per file (see [mining/progress_achievement/README.md](mining/progress_achievement/README.md))
- `mining/best/`: the fastest code for each mining item (see [Mining code](#mining-code))
- `sync.ps1`: copies code from the `MinerRun` save into the repo
- `deploy.ps1`: copies code from the repo into the `MinerRun` save
- `tools/check.py`: checks the code for mistakes without running the game

## Farming code

Each script targets one of the game's leaderboards and stops when it reaches the goal. The goal adapts automatically: a 32×32 farm with multiple drones, or an 8×8 farm with a single drone.

| File | Produces | Multi-drone goal | Single-drone goal |
|---|---|---|---|
| `farm_hay` | Hay | 2,000,000,000 | 100,000,000 |
| `farm_wood` | Wood | 10,000,000,000 | 500,000,000 |
| `farm_carrot` | Carrot | 2,000,000,000 | 100,000,000 |
| `farm_pumpkin` | Pumpkin | 200,000,000 | 10,000,000 |
| `farm_cactus` | Cactus | 33,554,432 | 131,072 |
| `farm_sunflower` | Power | 100,000 | 10,000 |
| `farm_maze` | Gold | 9,863,168 | 616,448 |
| `farm_dino` | Bone | 33,488,928 | None |

`farm_reset` is for the Fastest Reset leaderboard. It starts from a single plot with nothing unlocked and buys its way back to the leaderboard unlock, which costs 2,000,000 bones and 1,000,000 gold. A list at the top of the file sets the order of the unlocks, and the script reads every price with `get_cost()` and farms whatever is missing: hay, wood and carrots first, then pumpkins, cactus, power from sunflowers, Weird Substance from infected cactus, gold from mazes and bones from the dinosaur. It speeds up with more drones and a bigger farm along the way, and stops once the leaderboard is unlocked.

`farm_weird` has no leaderboard. It collects 2,000,000 Weird Substance for running `farm_maze` on the real farm, or stops when the fertilizer runs out.

### Leaderboard runs

`farm_leaderboard` starts an official leaderboard run for one of these scripts. Set `BOARD` at the top of the file, for example `"Hay"` or `"Hay_Single"`, and run it in the game. The `_Single` boards use the same script, since every script picks its goal from the number of drones. The game repeats short runs until they cover 2 hours of simulated time, then uploads the average.

| Board | Script | Best time |
|---|---|---|
| Hay / Hay_Single | `farm_hay` | — / — |
| Wood / Wood_Single | `farm_wood` | — / — |
| Carrots / Carrots_Single | `farm_carrot` | — / — |
| Pumpkins / Pumpkins_Single | `farm_pumpkin` | — / — |
| Cactus / Cactus_Single | `farm_cactus` | — / — |
| Sunflowers / Sunflowers_Single | `farm_sunflower` | — / — |
| Maze / Maze_Single | `farm_maze` | — / — |
| Dinosaur | `farm_dino` | — |
| Fastest_Reset | `farm_reset` | — |

## Mining code

`mining/best/` has the fastest code for each item from The Miner Was Replaced. Scripts start with `jump()` where the item allows it, which only works once per run. Most are copies of an achievement script in `mining/progress_achievement/`. Scripts with an underground leaderboard stop after making the leaderboard's amount, counted from what you had when they started. The rest run until you stop them.

| File | Produces | Method | Needs |
|---|---|---|---|
| `mine_block` | Block | Shallow columns, plus the Explosive Drill when it's unlocked | — |
| `mine_coal` | Coal | Layer by layer through the coal sheets, plus-pattern digs | — |
| `mine_rice` | Rice | Plant and harvest the clay sheet across the whole farm | — |
| `mine_iron` | Iron | Follow `prospect_iron()` to the nearest vein | Coal |
| `mine_quartz` | Quartz | Follow `prospect_quartz()` toward the nearest needle | Iron |
| `mine_pumpkin` | Pumpkin | Dig until a petrified pumpkin cube, then mine all of it | — |
| `mine_bamboo` | Bamboo | One drone per column, plucking fruit at the right height | Rice |
| `mine_mushroom` | Mushroom | Push matching mushroom blocks onto each other | — |
| `mine_dynamite` | Dynamite | Minesweeper solver on each dynamite stratum | — |
| `mine_gold` | Gold | Treasure maps on a 5x5 farm, dead ends cut out of the path | — |
| `mine_power` | Power | Find, measure, and restore pyramids, then harvest the sunflower | — |

### Underground leaderboard runs

`mine_leaderboard` starts an underground leaderboard run, the same way as `farm_leaderboard`. Set `BOARD` at the top of the file, for example `"Rice"` or `"Rice_Single"`, and run it in the game. On these boards the ground keeps giving the board's resource, for example only clay layers on Rice, and everything is unlocked with lots of power, except on Pyramids, where the power has to come from the pyramids.

| Board | Script | Goal (multi / single drone) | Best time |
|---|---|---|---|
| Ores / Ores_Single | `mine_quartz` | 20,000 / 4,000 quartz | — / — |
| Treasure_Map | `mine_gold` | 115,000 gold (8x8, one drone) | — |
| Rice / Rice_Single | `mine_rice` | 2,000,000 / 100,000 rice | — / — |
| Bamboo / Bamboo_Single | `mine_bamboo` | 500,000,000 / 25,000,000 bamboo | — / — |
| Dynamite / Dynamite_Single | `mine_dynamite` | 10,000,000 / 100,000 dynamite | — / — |
| Mushrooms / Mushrooms_Single | `mine_mushroom` | 240,000 / 30,000 mushrooms | — / — |
| Pyramids / Pyramids_Single | `mine_power` | 150,000 / 30,000 power | — / — |

There is no script yet for Fastest_Underground_Reset, which starts from nothing and has to unlock `Unlocks.Underground_Leaderboard`.

## File naming

The game keeps all code in one save folder. A file's prefix decides where it goes in the repo:

| File name in the game | Repo folder |
|---|---|
| `farm_hay` | `farming/` |
| `mine_coal` | `mining/best/` |
| `1_digging_down` | `mining/progress_achievement/` |

Files in `mining/progress_achievement/` are named after their achievement, with their place in the order in front, for example `1_digging_down`. The game cuts file names at 20 characters, so keep names short.

Files without one of these prefixes aren't copied. When using `import`, just write the file name, for example `import farm_hay`.

## Checking the code

The game's language is close enough to Python for Python to read it, so `tools/check.py` can find mistakes before the game does: syntax errors, names that are never defined (or used before the line that defines them), Python functions the game doesn't have (such as `sorted()` or `enumerate()`), and file names over 20 characters.

```powershell
python tools/check.py
```

It also runs on GitHub after every push.

## Copying code into the game

```powershell
powershell -ExecutionPolicy Bypass -File deploy.ps1
```

This runs the check first, then copies every script into the `MinerRun` save. It skips files the game already has, and leaves alone any game file with changes the repo doesn't have, so work done in the game isn't lost. Run `sync.ps1` first to bring those changes into the repo, or add `-Force` to overwrite them anyway. Every game file it replaces is backed up to `DeployBackup\` next to the `Saves` folder. New files only show up in the game after reloading the save. To use a different save, add `-SaveName SaveName`.

## Updating

1. Copy the latest code from the game save:

   ```powershell
   powershell -ExecutionPolicy Bypass -File sync.ps1
   ```

2. Commit and upload the changes:

   ```powershell
   git add .
   git commit -m "Update code"
   git push
   ```

To copy from a different save, add `-SaveName SaveName` to the end of the first command.

The script never deletes files from the repo. If a file was deleted in the game, the script only reports it, and you need to delete it from the repo yourself.
