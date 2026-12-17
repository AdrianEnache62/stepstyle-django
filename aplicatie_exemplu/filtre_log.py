import logging


# --- Laborator 7, task 4
# Un handler lasa sa treaca, implicit, nivelul lui si tot ce e mai grav.
# Cu acest filtru, un handler accepta DOAR mesajele de un anumit nivel,
# astfel incat in debug.log sa ajunga doar DEBUG, in info.log doar INFO etc.
class FiltruNivel(logging.Filter):
    def __init__(self, nivel):
        super().__init__()
        self.nivel = nivel

    def filter(self, record):
        return record.levelname == self.nivel
# ---
