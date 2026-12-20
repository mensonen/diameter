"""
Common message handling errors.
"""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import Avp


class AvpDecodeError(Exception):
    """An exception raised when an AVP value contains data that cannot be
    decoded into a python type."""
    pass


class AvpInvalidLengthError(AvpDecodeError):
    """An exception raised when an AVP value contains data with an invalid
    length."""
    def __init__(self, msg: str, failed_avp: "Avp"):
        AvpDecodeError.__init__(self, msg)
        self.failed_avp = failed_avp


class AvpEncodeError(Exception):
    """An exception raised when a value of an AVP has been set to something
    that the AVP type cannot encode."""
    pass
