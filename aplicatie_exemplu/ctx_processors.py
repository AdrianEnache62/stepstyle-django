from django.conf import settings

# --- Laborator 2, task 2, cer: 6
def date_firma(request):
    return {
        'firma': settings.DATE_FIRMA,
        'copyright': f"© 2026 {settings.DATE_FIRMA['nume']}. Toate drepturile rezervate.",
    }
# ---