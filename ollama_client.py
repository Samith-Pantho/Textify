import requests
import json

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        self.generate_url = f"{self.base_url}/api/generate"

    def generate(self, model, prompt, stream=False):
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": stream
        }
        
        max_tries = 2
        for attempt in range(max_tries):
            try:
                response = requests.post(self.generate_url, json=payload, stream=stream)
                response.raise_for_status()
                
                if stream:
                    return response
                else:
                    return response.json().get("response", "")
            except requests.exceptions.RequestException as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_tries - 1:
                    import time
                    time.sleep(3)
                else:
                    return None

    def stream_generate(self, model, prompt):
        response = self.generate(model, prompt, stream=True)
        if response:
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if not data.get("done"):
                        yield data.get("response", "")
                    else:
                        break
