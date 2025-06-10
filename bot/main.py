import os
import logging
from settings.database import create_tables, default_data
from settings.config import MEDIA_PATH
from handlers import *

def main():

    logging.basicConfig(filename="log.log", filemode="a",format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
    logger = logging.getLogger(__name__)

    print("Bot Runned")
    client.run_until_disconnected()


def check_db() -> None:

    if not os.path.exists('database.db'):
        print('database not found')
        create_tables()
    default_data()
    
def check_directory() -> None:
    if not os.path.exists(fr"./{MEDIA_PATH}"):
        os.mkdir(fr"./{MEDIA_PATH}")


if __name__ == '__main__':

    try:
        check_directory()
        check_db()
        main()
    except Exception as e:
        print("Error in run bot :", e)
