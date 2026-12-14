from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from database import Base, get_db


# pytest fixture with a FastAPI dependency override
@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from main import app

    engine = create_engine(
        f"sqlite:///{tmp_path/'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)

    TestSessionLocal = sessionmaker(autoflush=False, bind=engine)

    def override_get_db():
        with TestSessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


# API Integration Test
def test_cannot_delete_author_with_books(client):
    response = client.post(
        "/authors",
        json={"name": "Mira Vale", "country": "India"},
    )
    assert response.status_code == 201

    # Book Creation testing
    author_id = response.json()["id"]
    book_response = client.post(
        "/books",
        json={
            "title": "The Lantern Archive",
            "pages": 240,
            "published_year": 2024,
            "author_id": author_id,
        },
    )

    assert book_response.status_code == 201

    # Author Deletion test
    author_delete_response = client.delete(f"/authors/{author_id}")

    assert author_delete_response.status_code == 409

    # to check if both deletion left both the records and their link intact
    book_id = book_response.json()["id"]

    author_after_delete = client.get(f"/authors/{author_id}")
    book_after_delete = client.get(f"/books/{book_id}")

    assert author_after_delete.status_code == 200
    assert book_after_delete.status_code == 200
    assert book_after_delete.json()["author_id"] == author_id


def test_can_delete_author_without_books(client):
    response = client.post("/authors", json={"name": "Jhumpa Lahiri", "country": "USA"})
    assert response.status_code == 201

    author_id = response.json()["id"]

    delete_response = client.delete(f"/authors/{author_id}")
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    author_after_delete = client.get(f"/authors/{author_id}")
    assert author_after_delete.status_code == 404


def test_cannot_delete_missing_author(client):
    missing_author_delete_response = client.delete("/authors/1")
    assert missing_author_delete_response.status_code == 404


def test_cannot_create_book_with_missing_author(client):
    author_id = 1
    book_response = client.post(
        "/books",
        json={
            "title": "The Lantern Archive",
            "pages": 240,
            "published_year": 2024,
            "author_id": author_id,
        },
    )

    assert book_response.status_code == 404
    assert book_response.json()["detail"] == f"Author {author_id} not found"


def test_cannot_create_book_with_zero_pages(client):
    # Creating an author
    author_response = client.post(
        "/authors",
        json={"name": "Mira Vale", "country": "India"},
    )
    assert author_response.status_code == 201

    # Creating a book using the author _id with pages = 0
    author_id = author_response.json()["id"]
    book_response = client.post(
        "/books",
        json={
            "title": "The Lantern Archive",
            "pages": 0,
            "published_year": 2024,
            "author_id": author_id,
        },
    )

    assert book_response.status_code == 422

    # Checking validation error is specifically about pages
    assert any(
        error["loc"] == ["body", "pages"] for error in book_response.json()["detail"]
    )


def test_book_lifecycle(client):
    # Creating an author
    author_response = client.post(
        "/authors",
        json={"name": "Mira Vale", "country": "India"},
    )
    assert author_response.status_code == 201

    # Creating a book using the author _id
    author_id = author_response.json()["id"]
    book_response = client.post(
        "/books",
        json={
            "title": "The Lantern Archive",
            "pages": 10,
            "published_year": 2024,
            "author_id": author_id,
        },
    )
    assert book_response.status_code == 201

    book_id = book_response.json()["id"]

    # Updating the book
    book_update_response = client.put(
        f"/books/{book_id}",
        json={
            "title": "The Lantern",
            "pages": 10,
            "published_year": 2024,
            "author_id": author_id,
        },
    )

    assert book_update_response.status_code == 200

    book_after_update = client.get(f"/books/{book_id}")
    assert book_after_update.status_code == 200
    assert book_after_update.json()["title"] == "The Lantern"

    # Deleting the book
    book_delete_response = client.delete(f"/books/{book_id}")

    assert book_delete_response.status_code == 204
    assert book_delete_response.content == b""

    get_book_after_delete = client.get(f"/books/{book_id}")
    assert get_book_after_delete.status_code == 404


def test_can_update_author(client):
    # Creating an author
    author_response = client.post(
        "/authors",
        json={"name": "Mira Vale", "country": "India"},
    )
    assert author_response.status_code == 201

    author_id = author_response.json()["id"]

    author_update_response = client.put(
        f"/authors/{author_id}", json={"name": "Jhumpa Lahiri", "country": "USA"}
    )
    assert author_update_response.status_code == 200

    author_update_get = client.get(f"/authors/{author_id}")
    assert author_update_get.status_code == 200
    assert author_update_get.json()["name"] == "Jhumpa Lahiri"
    assert author_update_get.json()["country"] == "USA"
