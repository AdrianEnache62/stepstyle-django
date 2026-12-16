from django.core.signals import request_started
from django.dispatch import receiver

@receiver(request_started)
def mesaj_consola(sender, environ, **kwargs):
    print(f"S-a accesat pagina: {environ.get('PATH_INFO', '/')}")