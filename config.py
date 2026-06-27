import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = "cooksmartmm-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "cooksmartmm.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

#class Config:
 #   SECRET_KEY = "cooksmartmm-secret-key"