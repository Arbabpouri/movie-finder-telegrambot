# region imports

import os
import asyncio
import ffmpeg
import shortuuid
from settings.config import settings


def video_speed_up_sync(video_in_path: str) -> str | None:
    """
    Speed up video based on its duration using ffmpeg
    
    Args:
        video_in_path: Path to input video file
        
    Returns:
        Path to sped-up video or None if failed
    """
    
    video_out_path = None
    
    try:
        # Check file extension
        if not video_in_path.endswith((".mp4", ".mkv")):
            return video_in_path
        
        # Get video duration using ffprobe
        probe = ffmpeg.probe(video_in_path)
        video_time = float(probe['format']['duration'])
        
        # Calculate speed factor based on duration
        factor = 1
        
        if 0 < video_time <= 9:
            return video_in_path
        elif 9 < video_time <= 35:
            factor = video_time / 12
        elif 35 < video_time <= 60:
            factor = video_time / 17
        elif 60 < video_time <= 90:
            factor = video_time / 19
        else:
            return None
        
        # Generate output path
        video_out_path = fr"{settings.MEDIA_PATH.get_secret_value()}/{shortuuid.uuid()}.mp4"
        
        # Speed up video using ffmpeg
        (
            ffmpeg
            .input(video_in_path)
            .output(
                video_out_path,
                vf=f"setpts={1/factor}*PTS",  # Speed up video
                af=f"atempo={factor}",         # Speed up audio
                vcodec='libx264',
                preset='ultrafast',
                threads=10,
                acodec='aac',
                audio_bitrate='128k',
                loglevel='error'               # Reduce console output
            )
            .run(overwrite_output=True, quiet=True)
        )
        
        return video_out_path
    
    except ffmpeg.Error as e:
        # Cleanup on ffmpeg error
        if video_out_path and os.path.exists(video_out_path):
            os.remove(video_out_path)
        print(f"FFmpeg error: {e.stderr.decode() if e.stderr else str(e)}")
        return video_in_path
    
    except Exception as e:
        # Cleanup on any error
        if video_out_path and os.path.exists(video_out_path):
            os.remove(video_out_path)
        print(f"Error: {e}")
        return video_in_path
    
    
async def video_speed_up(video_in_path: str) -> str | None:
    
    try:
        speed_up_result = await asyncio.to_thread(video_speed_up_sync, video_in_path)
        return speed_up_result
    
    except Exception as e:
        print(e)
        return video_in_path


# endregion
