import os
import logging
from settings.database import create_tables, default_data
from handlers import *

def main():

    logging.basicConfig(filename="log.txt", filemode="a",format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
    logger = logging.getLogger(__name__)

    print("Bot Runned")
    client.run_until_disconnected()


def check_db() -> None:

    if not os.path.exists('database.db'):
        print('database not found')
        create_tables()
    default_data()
    
def check_directory() -> None:
    if not os.path.exists(r"./download"):
        os.mkdir(r"./download")

    if not os.path.exists(r"./download/video"):
        os.mkdir(r"./download/video")
    
    if not os.path.exists(r"./download/music"):
        os.mkdir(r"./download/music")
    
    if not os.path.exists(r"./download/image"):
        os.mkdir(r"./download/image")
        

if __name__ == '__main__':

    try:
        check_directory()
        check_db()
        main()
    except Exception as e:
        print("Error in run bot :", e)
