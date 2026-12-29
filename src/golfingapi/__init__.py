"""The official Python client for the Golfing API (https://golfingapi.com).

Golf results since 1860, leaderboards, hole by hole scorecards, every shot, strokes gained, golfers, majors and courses,
for men, women and seniors.

>>> from golfingapi import Client
>>> golf = Client("...")
>>> for event in golf.events.recent().items():
...     print(event["name"], *(w["name"] for w in event["winner"]))
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    GolfingAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "GolfingAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
