"""Check Linux directory events between mkdir and the first live handle."""

import ctypes
import os
import struct
import sys

# The importing shell holds this private queue across mkdir, mktemp and open.
# Descriptors 8 and 9 pin the lock and stage once their names are confirmed.
QUEUE = 7
EVENT = struct.Struct("iIII")
IN_MOVED_FROM, IN_MOVED_TO = 0x40, 0x80
IN_CREATE, IN_DELETE = 0x100, 0x200
IN_DELETE_SELF, IN_MOVE_SELF = 0x400, 0x800
IN_ISDIR = 0x40000000


def checked(result):
    if result < 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    return result


def start(command):
    # exec keeps the helper PID, including for INT/TERM during acquisition.
    libc = ctypes.CDLL(None, use_errno=True)
    fd = checked(libc.inotify_init1(os.O_NONBLOCK))
    if fd != QUEUE:
        os.dup2(fd, QUEUE)
        os.close(fd)
    os.set_inheritable(QUEUE, True)
    os.environ["_TAF_IMPORT_PID"] = str(os.getpid())
    os.execv("/bin/sh", ["sh", *command])


def watch(root):
    libc = ctypes.CDLL(None, use_errno=True)
    changes = IN_CREATE | IN_DELETE | IN_MOVED_FROM | IN_MOVED_TO
    checked(libc.inotify_add_watch(QUEUE, os.fsencode(root),
                                   changes | IN_MOVE_SELF | IN_DELETE_SELF))


def confirm(path):
    name = os.fsencode(os.path.basename(path))
    found = False
    while True:
        try:
            events = os.read(QUEUE, 65536)
        except BlockingIOError:
            break
        if not events:
            raise ValueError("missing directory event stream")
        offset = 0
        while offset < len(events):
            _, mask, _, length = EVENT.unpack_from(events, offset)
            offset += EVENT.size
            # Overflow, watch removal or a change to the root itself.
            if not length:
                raise ValueError("lost directory watch or resource root changed")
            child = events[offset:offset + length].rstrip(b"\0")
            offset += length
            # On Docker Desktop a previous rmdir can be mirrored after
            # the next mkdir, alongside an untyped CREATE. Keep DELETE in
            # the watch to separate successive CREATEs in the kernel queue.
            # Require exactly one typed directory creation and no moves.
            # A replacement must be created again or moved into place.
            if child != name or mask in (IN_CREATE, IN_DELETE, IN_DELETE | IN_ISDIR):
                continue
            if found or mask != (IN_CREATE | IN_ISDIR):
                raise ValueError("directory name changed during creation")
            found = True
    if not found:
        raise ValueError("directory creation not observed")


if __name__ == "__main__":
    try:
        action, *args = sys.argv[1:]
        if action == "start":
            start(args)
        elif action == "watch":
            watch(*args)
        elif action == "confirm":
            confirm(*args)
        else:
            raise ValueError("unknown guard operation")
    except (OSError, ValueError) as exc:
        sys.exit(f"resource directory guard: {exc}")
