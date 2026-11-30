from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session


def database_session(request: Request) -> Generator[Session, None, None]:
    session_factory = request.app.state.session_factory
    with session_factory() as session:
        yield session
