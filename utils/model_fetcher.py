import requests

def get_available_models(base_url="http://localhost:11434"):
    # Currently only supports Ollama for dynamic model fetching
    if not base_url or "api" in base_url: # basic check to see if it's a specialized endpoint
         url = f"{base_url}/api/tags" if not base_url.endswith("/api/tags") else base_url
    else:
         url = f"{base_url}/api/tags"

    try:
        response = requests.get(url, timeout=3)
        response.raise_for_status()
        models = response.json().get("models", [])
        return [m["name"] for m in models]
    except:
        return []

def get_default_model(base_url="http://localhost:11434"):
    models = get_available_models(base_url)
    return models[0] if models else "llama3.2"
