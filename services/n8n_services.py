import requests
import os
from dotenv import load_dotenv

load_dotenv()

class N8nService:
    def __init__(self):
        self.url = os.getenv("N8N_WEBHOOK_URL_GET")
        self.post_url = os.getenv("N8N_WEBHOOK_URL_POST")
        self.headers = {
            "Authorization": f"Bearer {os.getenv('N8N_TOKEN')}"
        }

    def get_reservations(self):
        try:
            response = requests.get(self.url, headers=self.headers, timeout=120)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as error:
            print(f"Error al leer las reservas: {error}")
            return []

    def send_reservation(self, new_payload):
        try:
            response = requests.post(self.post_url, json=new_payload, headers=self.headers, timeout=120)
        except requests.exceptions.RequestException as error:
            print(f"Error al enviar la reserva: {error}")
            return None
        
        return {
            "status": response.status_code,
            "message": response.text.strip(),
            "ok": response.ok
        }
