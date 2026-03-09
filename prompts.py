PROMPTS = {
    "polish": "Rewrite this text to sound polished and clear. Provide ONLY the improved text, no preamble or explanation:\n\n{}",
    "professional": "Rewrite this text in a professional tone. Provide ONLY the improved text, no preamble or explanation:\n\n{}",
    "email": "Convert this into a professional email. Provide ONLY the improved text, no preamble or explanation:\n\n{}",
    "research": "Rewrite this text in an academic research style. Provide ONLY the improved text, no preamble or explanation:\n\n{}",
    "simplify": "Simplify this text for easy understanding. Provide ONLY the improved text, no preamble or explanation:\n\n{}"
}

DEFAULT_STYLE = "polish"

def get_prompt(style, text):
    template = PROMPTS.get(style, PROMPTS[DEFAULT_STYLE])
    return template.format(text)
