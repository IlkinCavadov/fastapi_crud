import os
import hmac
from dotenv import load_dotenv
import secrets
import hashlib
import logging
import time
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, field
from typing import Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
from argon2.low_level import Type

class AuthenticationError(Exception):
    pass


