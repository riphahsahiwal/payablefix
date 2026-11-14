"""Extraction errors."""


class ExtractionError(Exception):
    """Raised when a document cannot be extracted at all.

    The service maps this to invoice status ``failed`` (API
    ``EXTRACTION_FAILED``) and the manual-entry path — never to a
    guessed extraction.
    """
