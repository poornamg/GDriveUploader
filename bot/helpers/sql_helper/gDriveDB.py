import threading
from oauth2client.client import OAuth2Credentials
from sqlalchemy import Column, BigInteger, String, LargeBinary
from bot.helpers.sql_helper import BASE, SESSION


class gDriveCreds(BASE):
    __tablename__ = "gDrive"
    chat_id = Column(BigInteger, primary_key=True)
    credential_string = Column(LargeBinary)


    def __init__(self, chat_id):
        self.chat_id = chat_id


gDriveCreds.__table__.create(checkfirst=True)

INSERTION_LOCK = threading.RLock()

def _set(chat_id, credential_string):
    with INSERTION_LOCK:
        saved_cred = SESSION.query(gDriveCreds).get(chat_id)
        if not saved_cred:
            saved_cred = gDriveCreds(chat_id)

        saved_cred.credential_string = credential_string.to_json().encode("utf-8")

        SESSION.add(saved_cred)
        SESSION.commit()


def search(chat_id):
    with INSERTION_LOCK:
        saved_cred = SESSION.query(gDriveCreds).get(chat_id)
        creds = None
        if saved_cred is not None and saved_cred.credential_string:
            try:
                creds = OAuth2Credentials.from_json(saved_cred.credential_string.decode("utf-8"))
            except (UnicodeDecodeError, ValueError, KeyError):
                creds = None
        return creds


def _clear(chat_id):
    with INSERTION_LOCK:
        saved_cred = SESSION.query(gDriveCreds).get(chat_id)
        if saved_cred:
            SESSION.delete(saved_cred)
            SESSION.commit()