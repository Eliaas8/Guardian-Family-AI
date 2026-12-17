import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker

load_dotenv()
url = URL.create("mysql+pymysql", username="guardian_app", password=os.environ["DB_CLAVE"],
                 host="127.0.0.1", port=3307, database="guardian")
motor = create_engine(url, pool_pre_ping=True, connect_args={"init_command":"SET time_zone='-05:00'"})
Sesion = sessionmaker(motor)
