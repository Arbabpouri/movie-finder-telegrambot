
import instaloader
from instaloader import Post
from settings.config import MEDIA_PATH
import re


insta_client = instaloader.Instaloader(
    download_video_thumbnails=False,
    download_geotags=False,
    save_metadata=False,
    download_comments=False,
    post_metadata_txt_pattern="",
    filename_pattern="{shortcode}",
)

class InstagramOrginal:
    
    def __init__(self, url: str) -> None:
        self.url = url
        self.shortcode = self.url.split('/')[-2]
        self.__post = None
        self.__insta_client: instaloader.Instaloader = insta_client
        self.__context: instaloader.InstaloaderContext = self.__insta_client.context
    
    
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
            media = self.__insta_client.download_post(post, target=MEDIA_PATH)
            
            if not media:
                return None
            
            media_address = fr"{MEDIA_PATH}/{self.shortcode}.{'mp4' if post.is_video else 'jpg'}"
            return media_address
        
        except Exception as e:
            print(e)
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
