from app import create_app


class TestConfig:
    TESTING = True
    SECRET_KEY = "test"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


def test_home_page():
    app = create_app(TestConfig)
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"GPRO Strategy V2" in response.data
