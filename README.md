# Commando Collection Trainer v3

## [⬇ Download CommandoTrainer.exe](https://github.com/PellCs/Commando-Collection-Trainer/releases/latest/download/CommandoTrainer.exe)

Windows only. No Python needed. Download it, close the game, then run it.

An unofficial, offline gameplay trainer for Commando Collection, with a simple window and no extra dependencies.

## Features

| Option | What it does |
| --- | --- |
| God Mode (Fall-Safe) | Blocks combat damage. Fall and acid deaths still happen. |
| Fire Boost | Turns on the Fire Boost gameplay behavior. |
| Infinite Ammo | Turns on the Infinite Ammo gameplay behavior. |

Supported editions: `C2`, `C2e`, `C2w`, `C2x`, `C3`. Only the exact game file revisions the trainer was built for are supported. After a game update, an edition may show as **Unsupported**.

## Running it

**From source** (Python 3.8 or newer, with Tkinter): double-click `Commando_Collection_Trainer_v3.pyw`.

**As a Windows exe:** run `build_exe.bat`. It installs or upgrades PyInstaller and creates `dist\CommandoTrainer.exe`.

## How to use

1. Close the game.
2. Check the game folder. Steam libraries are searched automatically; use **Browse** if yours isn't found.
3. Click the edition tiles to include or exclude them.
4. Switch on the options you want and press **Apply modifications**.

Apply sets the selected editions to exactly the switches that are on. An option that is switched off is removed from those editions.

To undo, select the editions and press **Restore originals**.

## Command line

```
python Commando_Collection_Trainer_v3.pyw --path "C:\path\to\Commando Collection" --status
python Commando_Collection_Trainer_v3.pyw --path "C:\path\to\Commando Collection" --apply --god --ammo
python Commando_Collection_Trainer_v3.pyw --path "C:\path\to\Commando Collection" --edition C3 --restore
```

## Safety and backups

- Before the first change, each game file is backed up next to the original as `<name>.swf.commando-original`. Don't delete or edit these.
- Unrecognized or partially modified files are refused.
- The trainer does not edit saves, Steam DLLs or achievement records.
- If something goes wrong, use Steam's **Verify integrity of game files**.

## Troubleshooting

- **Game folder not found:** browse to the `Commando Collection` folder or its `Data` folder.
- **Game.exe appears to be running:** close the game fully and try again.
- **Antivirus warning on the exe:** unsigned PyInstaller builds are sometimes flagged. You can read the source and run it directly instead.

## Disclaimer

This is a fan-made tool, not affiliated with or endorsed by the game's developers or publisher.
