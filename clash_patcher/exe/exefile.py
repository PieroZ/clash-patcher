"""Wczytany plik .exe: rozpoznany profil wersji gry i odczytane znaleziska."""
import os
import shutil

from clash_patcher.exe.profiles import PROFILES


class ExeFile:
    """Wczytany plik .exe + rozpoznany profil + odczytane wartosci znalezisk."""

    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            self.original = f.read()
        self.data = bytearray(self.original)
        self.profile_key = self._detect()
        self.profile = PROFILES[self.profile_key]
        self.problems = {}
        self.features = {}
        for ft in self.profile["features"]:
            err = ft.check(self.data)
            if err:
                self.problems[ft.key] = err
            else:
                self.features[ft.key] = ft

    def _detect(self):
        for key, p in PROFILES.items():
            if len(self.original) == p["size"]:
                return key
        raise ValueError(
            f"Nieznana wersja pliku ({len(self.original)} bajtów). Obsługiwane: "
            + ", ".join(f"{p['name']} ({p['size']} B)" for p in PROFILES.values()))

    def get(self, key):
        return self.features[key].read(self.data)

    def set(self, key, value):
        self.features[key].write(self.data, value)

    def changes(self):
        """Lista (offset, stary, nowy) zmienionych bajtow."""
        return [(i, self.original[i], self.data[i]) for i in range(len(self.data))
                if self.original[i] != self.data[i]]

    def save(self, path=None, backup=True):
        path = path or self.path
        if backup and os.path.exists(path) and not os.path.exists(path + ".bak"):
            shutil.copy2(path, path + ".bak")
        with open(path, "wb") as f:
            f.write(self.data)
        self.original = bytes(self.data)
        self.path = path
