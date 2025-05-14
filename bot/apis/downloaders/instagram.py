from uuid import uuid4
import aiohttp
import json
from apis.downloaders import BaseDownloader, MediasDownloaded
from moviepy import VideoFileClip
import re
import os




class InstagramSaveVideoSite(BaseDownloader):

    def __init__(self, url):
        super().__init__(url)
        self.__url = url
        self.__api_url = "https://savevideo.to/api/ajaxSearch"
        self.__vid_pattern = r'<a href="(.*?)" class="abutton is-success is-fullwidth  btn-premium mt-3" rel="nofollow" title="Download Video"'
        self.__img_pattern = r'<a id="(.*?)" href="(.*?)" class="abutton is-success is-fullwidth  btn-premium mt-3" rel="nofollow" title="Download Image"'
    
        self.__data = {
            'k_exp': '1740768308',
            'k_token': '29497fed40bf88b313de1db80f9063f6c0f4dc435c2c596f28c31a5dbfe6a8da',
            'q': str(self.__url),
            't': 'media',
            'lang': 'en',
            'v': 'v2'
        }

        self.__headers = {

        }


    async def download_video(self) -> MediasDownloaded:

        async with aiohttp.ClientSession() as session:

            async with session.post(url=self.__api_url, data=self.__data, headers=self.__headers) as response:

                if response.status != 200:
                    return MediasDownloaded(RESULT=False)                

                if result := await response.json():

                    result = result.get('data')
                                                        
                    urls = re.findall(self.__vid_pattern, result)

                    if not urls:
                        return MediasDownloaded(RESULT=None)
                                        
                    medias = MediasDownloaded()
                    medias.MEDIAS = []

                    try:
                    
                        for media in urls:

                            async with session.get(str(media)) as m:

                                ext = m.headers.get('content-type').split("/")[-1]
                                if ext == "webp": 
                                    ext = "jpg"
                                path = f"{self.save_video_path}/{uuid4()}.{ext}"

                                with open(path, "wb") as file:
                                    file.write(await m.read())

                                media_obj = MediasDownloaded(path)

                                medias.MEDIAS.append(media_obj)
                        
                    except: pass
                    
                    if medias.MEDIAS:                            
                        return medias
        
        return MediasDownloaded(RESULT=None)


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
                                
                all_medias = MediasDownloaded(MEDIAS=[])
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


class InstagramCodesterraSite(BaseDownloader):

    def __init__(self, url):
        super().__init__(url)

        self.__api_url = "https://tooltik.imgtype.com/getVideoUrls"
        self.__data = {"urls": [str(self.url)]}
        self.__header = {
            "Host": "tooltik.imgtype.com",
            "Content-Type": "application/json",
            "Content-Length": str(len(str(self.__data))),
            "User-Agent": "PostmanRuntime/7.43.2"
        }    

    async def download_video(self):

        try:
        
            async with aiohttp.ClientSession() as session:
                
                async with session.post(url=self.__api_url, headers=self.__header, data=json.dumps(self.__data)) as response:
                    
                    if response.status != 200:
                        return MediasDownloaded()
                    
                    
                    response = await response.json()
                    response = response.get('videoUrls', None)
                    if not response:
                        return MediasDownloaded()
                    
                    medias = response.get('data', None)
                    if not medias:
                        return MediasDownloaded()

                    medias_downloaded = MediasDownloaded()
                    
                    for media in medias[0:1]:

                        if url := media.get('url', None):

                            async with session.get(url=url) as media_geted:
                                print(media_geted.status)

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

                                medias_downloaded.MEDIAS.append(path)

                    return medias_downloaded
        
        except Exception as e:
            print("error in InstagramCodesterraSite class : ", e)
            return MediasDownloaded(RESULT=False)
  

async def instagram_client(url: str):

    def check_result(media) -> bool:
        print(media)

        if isinstance(media, MediasDownloaded) and media.MEDIAS:

            return True
        return False
    
    media = await InstagramInstantdpSite(url=url).download_video()

    if check_result(media=media):
        print(1)
        return media
    
    media = await InstagramCodesterraSite(url=url).download_video()

    if check_result(media=media):
        print(2)
        return media
    
    media = await InstagramSaveVideoSite(url=url).download_video()
    
    if check_result(media=media):
        print(3)
        return media
    
    return MediasDownloaded()
