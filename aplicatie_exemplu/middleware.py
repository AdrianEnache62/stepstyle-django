# --- Laborator 1, cer: 8
# --- Laborator 2, task 2, cer: 5 (IP-ul afisat in footer)
def get_ip(request):
    req_headers = request.META
    str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if str_lista_ip:
        return str_lista_ip.split(',')[-1].strip()
    else:
        return request.META.get('REMOTE_ADDR')

class IpMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        # setam IP-ul ca proprietate a cererii; il folosesc view-urile si template-urile
        request.ip_client = get_ip(request)
        response = self.get_response(request)
        return response
# ---