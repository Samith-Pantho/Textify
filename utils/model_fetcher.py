import requests

def get_available_models(base_url="http://localhost:11434"):
    url = f"{base_url}/api/tags"
    try:
        response = requests.get(url)
        response.raise_for_status()
        models = response.json().get("models", [])
        return [m["name"] for m in models]
    except Exception as e:
        print(f"Error fetching models: {e}")
        return []

def get_default_model(base_url="http://localhost:11434"):
    models = get_available_models(base_url)
    return models[0] if models else "llama3.2"
