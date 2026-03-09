import requests
import json
import time

class LLMClient:
    def __init__(self, provider="ollama", base_url="http://localhost:11434", api_key="", model="llama3.2"):
        self.provider = provider.lower()
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def generate(self, prompt):
        if self.provider == "ollama":
            return self._generate_ollama(prompt)
        else:
            return self._generate_openai_compatible(prompt)

    def _generate_ollama(self, prompt):
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        return self._post_request(url, payload, lambda r: r.json().get("response", ""))

    def _generate_openai_compatible(self, prompt):
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False
        }
        return self._post_request(url, payload, lambda r: r.json()["choices"][0]["message"]["content"], headers)

    def _post_request(self, url, payload, parser, headers=None):
        max_tries = 2
        for attempt in range(max_tries):
            try:
                response = requests.post(url, json=payload, headers=headers, timeout=30)
                response.raise_for_status()
                return parser(response)
            except Exception as e:
                print(f"LLM Attempt {attempt + 1} failed: {e}")
                if attempt < max_tries - 1:
                    time.sleep(2)
                else:
                    return None

    def test_connection(self):
        """Simple health check based on provider."""
        try:
            if self.provider == "ollama":
                resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
                return resp.status_code == 200
            else:
                # For OpenAI compatible, we just try to list models or check 401/200
                headers = {"Authorization": f"Bearer {self.api_key}"}
                resp = requests.get(f"{self.base_url}/models", headers=headers, timeout=5)
                # Some local LLMs return 200 even without key, some return 401 if key is missing
                return resp.status_code in [200, 401] 
        except:
            return False
