import logging


# --- Laborator 7, task 4
class FiltruNivel(logging.Filter):
    def __init__(self, nivel):
        super().__init__()
        self.nivel = nivel

    def filter(self, record):
        return record.levelname == self.nivel
# ---
