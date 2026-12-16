from django.apps import AppConfig


class AplicatieExempluConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'aplicatie_exemplu'

    def ready(self):
        from . import signals
        return super().ready()