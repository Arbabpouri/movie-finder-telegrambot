import os
import instaloader
from instaloader import Post
from settings.config import MEDIA_PATH, INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, PROXYS


insta_client = instaloader.Instaloader(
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

if PROXYS:
    insta_client.context._session.proxies.update(PROXYS)
    insta_client.context._session.verify = False


if os.path.exists(fr"{INSTAGRAM_USERNAME}.session"):

    insta_client.load_session_from_file(username=INSTAGRAM_USERNAME, filename=fr"{INSTAGRAM_USERNAME}.session")

else:
    try:
        insta_client.login(user=INSTAGRAM_USERNAME, passwd=INSTAGRAM_PASSWORD)
        insta_client.save_session_to_file(filename=fr"{INSTAGRAM_USERNAME}.session")
    
    except Exception as e:
        print("error in login to instagram acc :", e)
        exit(1)
    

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
                
            media = self.__insta_client.download_post(post, target=MEDIA_PATH)
            
            if not media:
                return None
            
            media_address = fr"{MEDIA_PATH}/{post.shortcode}.{'mp4' if post.is_video else 'jpg'}"
            return [media_address]
        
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
