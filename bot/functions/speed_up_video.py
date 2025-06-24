# region imports

import os
import asyncio
import warnings
from moviepy import VideoFileClip
from shortuuid import uuid
from settings.config import MEDIA_PATH


warnings.simplefilter("ignore", UserWarning)

# endregion



# region fuctions


def video_speed_up_sync(video_in_path: str) -> str | None:
    
    try:
        
        video_out_path = None
        
        if not video_in_path.endswith((".mp4", ".mkv")):
            return video_in_path
        
        with VideoFileClip(video_in_path) as in_clip:
            
            video_time = in_clip.duration
            factor = 1
            
            if 0 < video_time <= 9:
                factor = video_time / 1
                
            elif 9 < video_time <= 35:
                factor = video_time / 12
            
            elif 35 < video_time <= 60:
                factor = video_time / 17
            
            elif 60 < video_time <= 90:
                factor = video_time / 19
                
            else:
                return None
                
            in_clip = in_clip.with_speed_scaled(factor=factor)
            video_out_path = fr"{MEDIA_PATH}/{uuid()}.mp4"
            in_clip.write_videofile(video_out_path, preset="ultrafast", threads=10, codec="libx264", audio=False, logger=None)
            return video_out_path
    
    except Exception as e:
        
        if video_out_path and os.path.exists(video_out_path):
            os.remove(video_out_path)
            
        print(e)
        return video_in_path
    
    
async def video_speed_up(video_in_path: str) -> str | None:
    
    try:
        speed_up_result = await asyncio.to_thread(video_speed_up_sync, video_in_path)
        return speed_up_result
    
    except Exception as e:
        print(e)
        return video_in_path


# endregion
