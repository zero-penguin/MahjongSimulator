from sqlalchemy import create_engine, MetaData
# from sqlalchemy.orm import sessionmaker
# from game.model.tiles import Base
import os

DEBUG = os.getenv("DEBUG", "1") == "1"  # 環境変数で切り替え可能

if DEBUG:
    DB_USER = "ttaimahjong"
    DB_PASSWORD = ")HB</hiJ/EtAEu3*"
    DB_HOST = "localhost"
    DB_NAME = "ttaimahjong"
else:
    DB_USER = "ttaimahjong"
    DB_PASSWORD = ")HB</hiJ/EtAEu3*"
    DB_HOST = "172.25.111.5"
    DB_NAME = "ttaimahjong"

# SQLAlchemy MySQL接続文字列
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"

class DBClass:
    def __init__(self, db_name:str):
        self.schema = db_name
        self.engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=3600, echo=False)

        self.metadata = MetaData(schema=self.schema)
        self.metadata.reflect(bind=self.engine, schema=self.schema)

# セッション作成
# SessionLocal = sessionmaker(bind=engine)

# テーブル作成（まだ作成されていない場合のみ）
# Base.metadata.create_all(engine)
