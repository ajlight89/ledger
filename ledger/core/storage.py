"""Storage: save the book to a JSON file and load it back."""

import json
from pathlib import Path

from ledger.core.book import Book
from ledger.core.exceptions import LedgerError, StorageError

# The file both front ends use: a Ledger folder in the user's home folder,
# such as C:\Users\aaron\Ledger\ledger.json.
DATA_PATH = Path.home() / "Ledger" / "ledger.json"


def save_book(book: Book, path: Path = DATA_PATH) -> None:
    """Safely write the book to path using atomic file replacement.

    A file system error raises StorageError.
    """
    temp_path = path.with_suffix(path.suffix + ".tmp")

    try:
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write the new data to a separate temporary file.
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(book.to_dict(), file, indent=2)
            file.flush()

            # Request that the operating system flush file data to disk.
            import os

            os.fsync(file.fileno())

        # Replace the original only after the temporary file is complete.
        temp_path.replace(path)

    except OSError as err:
        raise StorageError(f"Ledger could not save your data to {path}.") from err

    finally:
        # Clean up an incomplete temp file if one remains.
        try:
            if temp_path.exists():
                temp_path.unlink()
        except OSError:
            pass


def load_book(path: Path = DATA_PATH) -> Book:
    """Read the book from path.

    If there is no file yet (the first time Ledger runs), an empty book is
    returned. A file that can't be read, or whose contents can't be turned
    back into a book, raises StorageError.
    """
    if not path.exists():
        return Book()
    try:
        with path.open(encoding="utf-8") as file:
            return Book.from_dict(json.load(file))
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ArithmeticError,
        LedgerError,
    ) as err:
        raise StorageError(f"{path} is damaged and could not be loaded.") from err
