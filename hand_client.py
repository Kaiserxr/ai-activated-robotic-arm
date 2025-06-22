"""Send grip and release commands to the ESP32 over Wi-Fi."""
import requests


class HandClient:
    def __init__(self, address, timeout=1.0):
        self.base_url = f"http://{address}"
        self.timeout = timeout

    def _post(self, command):
        try:
            requests.post(f"{self.base_url}/{command}", timeout=self.timeout).raise_for_status()
            return True
        except requests.RequestException as error:
            print(f"Hand did not accept '{command}': {error}")
            return False

    def grip(self):
        return self._post("grip")

    def release(self):
        return self._post("release")


class DryRunHand:
    """Stand-in used to test detection without the hardware."""

    def grip(self):
        print("[dry run] grip")
        return True

    def release(self):
        print("[dry run] release")
        return True
