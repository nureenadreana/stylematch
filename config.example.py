class Config:
    SECRET_KEY = "tukar-ini"
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://stylematch_user:KATA_LALUAN@localhost/stylematch"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
