from endstone import Player
from endstone.plugin import Plugin
from endstone.event import event_handler, PlayerDeathEvent, PlayerJoinEvent
import sqlite3
import threading
from typing import Optional

class KDRAPI:
    def __init__(self, plugin: Plugin) -> None:
        self.plugin = plugin
        self.plugin.data_folder.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        try:
            self.connect: Optional[sqlite3.Connection] = sqlite3.connect(self.plugin.data_folder / "database.db")
            with self.lock:
                with self.connect:    
                    self.connect.execute("CREATE TABLE IF NOT EXISTS kdr (name TEXT PRIMARY KEY, kills REAL, deaths REAL)")
        except Exception as e:
            self.plugin.logger.error(str(e))

    def close(self) -> None:
        if self.connect is None:
            return
        self.connect.close()

    def _is_player_registered(self, name: str) -> bool:
        if self.connect is None:
            return False
        try:
            with self.lock:
                with self.connect:
                    row = self.connect.execute("SELECT * FROM kdr WHERE name = ?", (name,)).fetchone()
                    return True if row is not None else False
        except Exception as e:
            self.plugin.logger.error(str(e))
            return False

    def get_player_kills(self, name: str) -> int:
        if self.connect is None or not self._is_player_registered(name):
            return 0
        try:
            with self.lock:
                with self.connect:
                    row = self.connect.execute("SELECT kills FROM kdr WHERE name = ?", (name,)).fetchone()
                    return row[0] if row is not None else 0
        except Exception as e:
            self.plugin.logger.error(str(e))
            return 0

    def get_player_deaths(self, name: str) -> int:
        if self.connect is None or not self._is_player_registered(name):
            return 0
        try:
            with self.lock:
                with self.connect:
                    row = self.connect.execute("SELECT deaths FROM kdr WHERE name = ?", (name,)).fetchone()
                    return row[0] if row is not None else 0
        except Exception as e:
            self.plugin.logger.error(str(e))
            return 0

    def add_player_kills(self, name: str, count: int) -> None:
        if self.connect is None or not self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("UPDATE kdr SET kills = kills + ? WHERE name = ?", (count, name))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

    def remove_player_kills(self, name: str, count: int) -> None:
        if self.connect is None or not self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("UPDATE kdr SET kills = kills - ? WHERE name = ?", (count, name))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

    def add_player_deaths(self, name: str, count: int) -> None:
        if self.connect is None or not self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("UPDATE kdr SET deaths = deaths + ? WHERE name = ?", (count, name))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

    def remove_player_deaths(self, name: str, count: int) -> None:
        if self.connect is None or not self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("UPDATE kdr SET deaths = deaths - ? WHERE name = ?", (count, name))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

    def register_player(self, name: str) -> None:
        if self.connect is None or self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("INSERT OR IGNORE INTO kdr (name, kills, deaths) VALUES (?, ?, ?)", (name, 0, 0))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

    def unregister_player(self, name: str) -> None:
        if self.connect is None or not self._is_player_registered(name):
            return
        try:
            with self.lock:
                with self.connect:
                    self.connect.execute("DELETE FROM kdr WHERE name = ?", (name,))
                    self.connect.commit()
        except Exception as e:
            self.plugin.logger.error(str(e))

class KDR(Plugin):
    api_version = "0.11"
    prefix = "KDR"

    def on_enable(self) -> None:
        self.logger.info("KDR Plugin has loaded!")
        self.register_events(self)
        self.api = KDRAPI(self)

    def on_disable(self) -> None:
        self.api.close()

    @event_handler
    def on_join(self, event: PlayerJoinEvent) -> None:
        self.api.register_player(event.player.name)

    @event_handler
    def on_death(self, event: PlayerDeathEvent) -> None:
        if event.damage_source.actor is not None:
            if isinstance(event.damage_source.damaging_actor, Player):
                self.api.add_player_kills(event.damage_source.damaging_actor.name, 1)
        self.api.add_player_deaths(event.player.name, 1)