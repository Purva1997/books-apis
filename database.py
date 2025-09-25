from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker


engine = create_engine('postgresql://neondb_owner:npg_oY83WjwRHgsO@ep-green-hall-ad532017-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require', echo=True)

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()