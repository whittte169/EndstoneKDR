# EndstoneKDR

A lightweight Kill/Death Ratio (KDR) plugin for Minecraft Bedrock Edition servers running [Endstone](https://github.com/EndstoneMC/endstone).

## Fixed
- When player had killed by another player, kill point will give to the him, but not for killer.

## Features

- Automatic player registration on join.
- Automatic kill and death tracking.
- SQLite database for persistent statistics.
- Thread-safe database operations.
- Public `KDRAPI` for managing player statistics.

## Requirements

- Endstone `0.11.0` or newer
- Python 3.10+

## Installation

1. Download the latest release.
2. Place the plugin in your Endstone server's plugins directory.
3. Restart the server.

## API

The plugin provides `KDRAPI` with methods for managing player statistics:

| Method | Description |
|---|---|
| `get_player_kills(name)` | Get a player's kills |
| `get_player_deaths(name)` | Get a player's deaths |
| `add_player_kills(name, count)` | Add kills |
| `remove_player_kills(name, count)` | Remove kills |
| `add_player_deaths(name, count)` | Add deaths |
| `remove_player_deaths(name, count)` | Remove deaths |
| `register_player(name)` | Register a player |
| `unregister_player(name)` | Unregister a player |

## License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 white