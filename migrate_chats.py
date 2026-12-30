from sqlalchemy import inspect, select, text, update

from app.database import Base, SessionLocal, engine
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message

Base.metadata.create_all(bind=engine)

columns = [c["name"] for c in inspect(engine).get_columns("messages")]
if "conversation_id" not in columns:
    with engine.begin() as connection:
        connection.execute(text(
            "ALTER TABLE messages ADD COLUMN conversation_id INT NULL, "
            "ADD INDEX (conversation_id), "
            "ADD FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE"
        ))

# Put old messages into one "Earlier chat" per user
with SessionLocal() as db:
    orphans = select(Message.user_id).where(Message.conversation_id.is_(None)).distinct()
    for user_id in db.scalars(orphans).all():
        conversation = Conversation(user_id=user_id, title="Earlier chat")
        db.add(conversation)
        db.flush()
        db.execute(
            update(Message)
            .where(Message.user_id == user_id, Message.conversation_id.is_(None))
            .values(conversation_id=conversation.id)
        )
    db.commit()

print("Done")