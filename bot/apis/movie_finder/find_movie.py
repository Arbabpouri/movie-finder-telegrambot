import requests
import json
from settings.strings import finded_movie, MOVIE_NOT_FOUND


def find_movie(media_dir: str) -> str | None:
    url = "https://wgi2fk5tfq.eu-central-1.awsapprunner.com/api/process-video-clip"

    headers = {
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9,fa;q=0.8",
        "Connection": "keep-alive",
        "Origin": "https://www.movie-identifier.com",
        "Referer": "https://www.movie-identifier.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "cross-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
        "sec-ch-ua": '"Chromium";v="136", "Google Chrome";v="136", "Not.A/Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"'
    }

    ext = 'video/mp4' if media_dir.split('.')[-1] == 'mp4' else 'image/jpeg'
    files = {
        'video': (media_dir, open(media_dir, 'rb'), ext)
    }

    response = requests.post(url, headers=headers, files=files)

    if response.status_code != 200:
        return None
    
    result = json.loads(response.text)
    data = result.get('filmData', None)
    if data:
        result = json.loads(result['filmData'])
    
    if result.get('name', None):
        return finded_movie(
            name=result.get('name', None),
            director=result.get('director', None),
            actors=result.get('actors', None),
            year=result.get('year', None),
            country=result.get('country', None),
            genre=result.get('genre', None)
        )
    return MOVIE_NOT_FOUND