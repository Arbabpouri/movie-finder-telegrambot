import re

def clean_string(input_str):
    pattern = r'[^\u0600-\u06FF\uFB8A\u067E\u0686\u06AF\u200C\u200Fa-zA-Z0-9]'
    cleaned_str = re.sub(pattern, '', input_str)
    return cleaned_str.lower().strip()
