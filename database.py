

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-47074b47b0ae49d9a1a45a6d62b4b1fa-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNTA5NzMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMGNhLWI4MDEtN2Q1ZC1hN2MxLTg3OWE4MDg1Y2Q4NiJdfSwicnciOnsibnMiOlsiMDE5ZWMwY2EtYjgwMS03ZDVkLWE3YzEtODc5YTgwODVjZDg2Il19fSwicmlkIjoiZDY1ZmJhNDUtYWZlZi00NzcwLWEwNjYtZjFlY2ExNDYxMjFiIn0.NacMLfxKGzc5xXRg6S6exAv9hTTxOHOVpiluFYwfQ25rmEE0t8rZkdj9HqQDCeQaCxT2P6QoV2H1pLW4WVxdDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

