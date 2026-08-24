import os
import aiohttp
import httpx
import instaloader
from instaloader import Post
from urllib import parse
from settings.config import settings
    

class InstagramOrginal:
    
    def __init__(self, url: str) -> None:
        self.url = url
        self.shortcode = self.url.split('/')[-2]
        self.__post = None
        
        self.__insta_client: instaloader.Instaloader = instaloader.Instaloader(
        download_video_thumbnails=False,
        download_geotags=False,
        save_metadata=False,
        download_comments=False,
        post_metadata_txt_pattern="",
        filename_pattern="{shortcode}",
        user_agent="Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36",
        quiet=True,
        sleep=True,
        request_timeout=60,
        max_connection_attempts=1
        
    )

        if settings.PROXYS:
            self.__insta_client.context._session.proxies.update(settings.PROXYS)
            self.__insta_client.context._session.verify = False


        if os.path.exists(fr"{settings.INSTAGRAM_USERNAME.get_secret_value()}.session"):

            self.__insta_client.load_session_from_file(username=settings.INSTAGRAM_USERNAME.get_secret_value(), filename=fr"{settings.INSTAGRAM_USERNAME.get_secret_value()}.session")

        else:
            try:
                self.__insta_client.login(user=settings.INSTAGRAM_USERNAME.get_secret_value(), passwd=settings.INSTAGRAM_PASSWORD.get_secret_value())
                self.__insta_client.save_session_to_file(filename=fr"{settings.INSTAGRAM_USERNAME.get_secret_value()}.session")
            
            except Exception as e:
                print("error in login to instagram acc :", e)
                exit(1)
        
        self.__context: instaloader.InstaloaderContext = self.__self.__insta_client.context
    
    async def get_post(self) -> Post | None:
        try:
            if not self.__post:
                self.__post = instaloader.Post.from_shortcode(context=self.__context, shortcode=self.shortcode)
            return self.__post
        
        except Exception as e:
            print("error in get_post :", e)
            return None
     
    async def download_post(self) -> str | None:
        try:
            post = await self.get_post()
            
            if post.typename == "GraphSidecar":
                slides = list(post.get_sidecar_nodes())
                first_node = slides[0]
                
                
                if first_node.is_video:
                    media_type = "video"
                    media_url = first_node.video_url
                else:
                    media_type = "image"
                    media_url = first_node.display_url
                
                post = Post(
                    post._context,
                    node={
                        "__typename": f"Graph{media_type.capitalize()}",
                        "display_url": media_url,
                        "video_url": media_url if media_type == "video" else None,
                        "is_video": first_node.is_video,
                        "taken_at_timestamp": post.date_utc.timestamp(),
                        "shortcode": post.shortcode
                    }
                )
                
            media = self.__self.__insta_client.download_post(post, target=settings.MEDIA_PATH.get_secret_value())
            
            if not media:
                return None
            
            media_address = fr"{settings.MEDIA_PATH.get_secret_value()}/{post.shortcode}.{'mp4' if post.is_video else 'jpg'}"
            return media_address
        
        except Exception as e:
            print("Error in Instagram client:", e)
            return None
       
    async def get_caption(self) -> str | None:
        
        try:
            
            post = await self.get_post()
            return post.caption or None
        
        except:
            
            return None
    
    async def get_hashtags(self) -> list[str] | None:
        
        try:
            
            post = await self.get_post()
            return post.caption_hashtags or None
        
        except:
            
            return None


class InstagramV1:
    
    def __init__(self, url: str) -> None:
        
        self.url = url
        self.shortcode = self.url.split('/')[-2]
        self.__API_URL__ = f"https://api.one-api.ir/instagram/v1/post/?shortcode={self.shortcode}"
        self.__HEADERS__ = {
            "one-api-token": settings.INSTAGRAMV1_API_KEY.get_secret_value()
        }
        self.___DOWNLOAD_HEADERS__ = {
        }
        self.__post = None
           
    async def get_posts(self) -> dict | None:
        
        try:
            
            timeout = aiohttp.ClientTimeout(total=20)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url=self.__API_URL__, headers=self.__HEADERS__) as post:
                    if post.status != 200:
                        return None
                    self.__post = await post.json()
                    
                    if self.__post and self.__post.get('status', None) == 200:
                        self.__post = self.__post.get("result", None)
                        if self.__post:
                            return self.__post
                    return None
        
        except Exception as e:
            print("error in InstagramV1.get_posts method : ", e)
            return None
    
    async def download_post(self) -> str | None:
        
        try:
            media_type = None
            
            if not self.__post:
                return None
            
            medias = self.__post.get("media", None)
            if not medias:
                return None
            
            media: dict = medias[0]
            
            media_url = media.get("url", None)
            media_type = media.get("type", None)
            if not media_url or not media_type:
                return None
            
            self.___DOWNLOAD_HEADERS__["Host"] = parse.urlparse(media_url).netloc
            async with httpx.AsyncClient(follow_redirects=True) as session:
                media_downloaded = await session.get(url=media_url, headers=self.___DOWNLOAD_HEADERS__)
                
                if media_downloaded.status_code != 200:
                    return None
                media_type = 'mp4' if media_type == 'video' else 'jpg'
                media_path = f"{settings.MEDIA_PATH.get_secret_value()}/{self.shortcode}.{media_type}"
                with open(media_path, "wb") as media_file:
                    media_file.write(media_downloaded.content)
                
                return media_path
        
        except Exception as e:
            if media_type and os.path.exists(fr"{settings.MEDIA_PATH.get_secret_value()}/{self.shortcode}.{media_type}"):
                os.remove(fr"{settings.MEDIA_PATH.get_secret_value()}/{self.shortcode}.{media_type}")
            
            print("error in InstagramV1.download_post method : ", e)
            return None
     
    async def get_caption(self) -> str | None:
        
        try:
            
            return self.__post.get("caption", None) if self.__post else None
        
        except Exception as e:
            print("error in InstagramV1.get_caption method : ", e)
            return None
        