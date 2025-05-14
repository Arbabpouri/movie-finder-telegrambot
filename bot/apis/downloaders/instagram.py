import json
import aiohttp
from uuid import uuid4
from apis.downloaders import BaseDownloader, MediasDownloaded



class InstagramInstantdpSite(BaseDownloader):

    def __init__(self, url):
        super().__init__(url)

        self.__url = url
        self.__api_url = f"https://api.instantdp.com/igdl"
        self.__data = {
            "url": str(self.__url)
        }
        self.__data = json.dumps(self.__data)
        self.__header = {
            "postman-token": "c93e617f-c2bd-47ad-b27b-a9770e4829d9",
            "Host": "api.instantdp.com",
            "Content-Type": "application/json",
            "Content-Length": str(len(self.__data)),
            "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
        }
        self.__header_media = {
            "Host": "api.instantdp.com",
            "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
        }

    async def download_video(self) -> MediasDownloaded:

        async with aiohttp.ClientSession() as session:

            async with session.post(url=self.__api_url, headers=self.__header, data=self.__data) as response:
    
                if response.status != 200:
                    return MediasDownloaded(RESULT=False)
                
                if result := await response.json():
                    status = result.get('success', None)

                    if not status:
                        return MediasDownloaded(RESULT=None)
            
                medias = result.get("data", None)

                if not medias:
                    return MediasDownloaded()
                                
                all_medias = MediasDownloaded()
                first_media_url = None

                for media in medias[:1]:

                    try:

                        url = media.get('url', None)

                        if url and str(url) == first_media_url:  # if media exist
                            break
                        
                        async with aiohttp.ClientSession() as get_media:


                            if url:

                                async with get_media.get(url=str(url)) as media_geted:

                                    if media_geted.status != 200:
                                        continue

                                    ext = media_geted.headers.get("Content-Type", None)

                                    if not ext:

                                        return MediasDownloaded()

                                    if ext in ("application/octet-stream", "video/mp4"):
                                        ext = ".mp4"
                                    elif ext == "image/jpeg": 
                                        ext = ".jpg"
                                    else:
                                        continue

                                    path = f"{self.save_video_path}/{uuid4()}{ext}"

                                    with open(path, "wb") as file:
                                        file.write(await media_geted.read())

                                    all_medias.MEDIAS.append(path)

                                    if not first_media_url:
                                        first_media_url = str(url)


                    except Exception as e:
                        print(e)

                if all_medias.MEDIAS:
                    return all_medias
        
        return MediasDownloaded(RESULT=None)


def instagram_client(url: str):
    
    try:
    
        insta = InstagramInstantdpSite(url=url).download_video()
        
        if insta:
            return insta
        
        return MediasDownloaded()
    
    except :
    
        return MediasDownloaded()
