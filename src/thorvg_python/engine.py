from __future__ import annotations

import ctypes
import os
import sys
import sysconfig
from types import TracebackType

from .base import Result


def _load_lib_with_prefix_suffix(
    lib_prefix: str, lib_suffix: str
) -> ctypes.CDLL | None:
    package_dir = os.path.dirname(__file__)
    thorvg_lib_name = lib_prefix + "thorvg" + lib_suffix
    thorvg_lib_path_local = os.path.join(package_dir, thorvg_lib_name)

    if os.path.isfile(thorvg_lib_path_local):
        thorvg_lib_path = thorvg_lib_path_local
    elif os.path.isfile(thorvg_lib_name):
        thorvg_lib_path = os.path.abspath(thorvg_lib_name)
    else:
        thorvg_lib_path = thorvg_lib_name

    try:
        return ctypes.cdll.LoadLibrary(thorvg_lib_path)
    except OSError:
        return None


def _load_lib(thorvg_lib_path: str | None = None) -> ctypes.CDLL | None:
    if thorvg_lib_path:
        try:
            return ctypes.cdll.LoadLibrary(thorvg_lib_path)
        except OSError:
            return None

    if sys.platform.startswith(("win32", "cygwin", "msys", "os2")):
        lib = _load_lib_with_prefix_suffix("", "-1.dll")
    elif sys.platform.startswith("darwin"):
        lib = _load_lib_with_prefix_suffix("lib", "-1.dylib")
    else:
        lib = _load_lib_with_prefix_suffix("lib", "-1.so")

    if lib:
        return lib

    lib_suffixes: list[str] = []
    shlib_suffix = sysconfig.get_config_var("SHLIB_SUFFIX")
    if isinstance(shlib_suffix, str):
        lib_suffixes.append(shlib_suffix)
    if sys.platform.startswith(("win32", "cygwin", "msys", "os2")):
        lib_prefixes = ("", "lib")
    elif sys.platform.startswith("darwin"):
        lib_prefixes = ("lib", "")
    else:
        lib_prefixes = ("lib", "")
    lib_suffixes.extend([".so", "-0.dll", ".dll", ".dylib"])

    for lib_prefix in lib_prefixes:
        for lib_suffix in set(lib_suffixes):
            lib = _load_lib_with_prefix_suffix(lib_prefix, lib_suffix)
            if lib:
                return lib

    return None


THORVG_LIB = _load_lib()


class Engine:
    """
    Engine API

    A module enabling initialization and termination of the TVG engines.
    """

    def __init__(
        self,
        thorvg_lib_path: str | None = None,
        threads: int = 0,
    ) -> None:
        self.threads = threads
        self._load_lib(thorvg_lib_path)
        self.init_result = self.init(threads)

    def _load_lib(self, thorvg_lib_path: str | None = None) -> None:
        if thorvg_lib_path is None:
            if THORVG_LIB is None:
                raise OSError("Could not load thorvg library")
            else:
                self.thorvg_lib = THORVG_LIB
                return

        thorvg_lib = _load_lib(thorvg_lib_path)
        if thorvg_lib is None:
            raise OSError(f"Could not load thorvg library from {thorvg_lib_path}")
        else:
            self.thorvg_lib = thorvg_lib

    def __del__(self) -> None:
        if self.thorvg_lib:
            self.term()

    def __enter__(self) -> "Engine":  # noqa
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self.thorvg_lib:
            self.term()

    def init(self, threads: int) -> Result:
        """Initializes TVG engines.

        Sets up the internal task scheduler and launches the specified
        number of worker threads for parallel rendering operations.

        :param int threads: The number of worker threads to create. A value of 0 disables worker threads.

        :rtype: thorvg_python.base.Result

        .. note::
            Initialization is reference-counted. Each successful call increments the reference count.
            The worker thread count is determined by the first successful initialization and remains
            unchanged until the engine is fully terminated.
        .. warning::
            Each Engine.init() call must be paired with a Engine.term() call on the same thread.
        .. seealso:: Engine.term()
        """
        self.thorvg_lib.tvg_engine_init.argtypes = [ctypes.c_uint32]
        self.thorvg_lib.tvg_engine_init.restype = Result
        return self.thorvg_lib.tvg_engine_init(ctypes.c_uint32(threads))

    def term(self) -> Result:
        """Terminates TVG engines.

        Releases internal resources and shuts down worker threads initialized by Engine.init().

        :return: Result.INSUFFICIENT_CONDITION If the engine is not initialized.
        :rtype: thorvg_python.base.Result

        .. note::
            Initialization is reference-counted. Each call to @ref tvg_engine_term() decrements the reference count,
            and the engine is fully terminated only when the count reaches zero.
        .. warning::
            Each Engine.init() call must be paired with a Engine.term() call on the same thread.
        .. seealso:: Engine.init()
        """
        self.thorvg_lib.tvg_engine_term.argtypes = []
        self.thorvg_lib.tvg_engine_term.restype = Result
        return self.thorvg_lib.tvg_engine_term()

    def version(self) -> tuple[Result, int, int, int, str | None]:
        """
        Retrieves the version of the TVG engine.

        :return: Result.SUCCESS
        :rtype: thorvg_python.base.Result
        :return: A major version number.
        :rtype: int
        :return: A minor version number.
        :rtype: int
        :return: A micro version number.
        :rtype: int
        :return: The version of the engine in the format major.minor.micro, or a ``None`` in case of an internal error.
        :rtype: Optional[str]

        .. versionadded:: 0.15
        """
        self.thorvg_lib.tvg_engine_version.argtypes = [
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_char_p),
        ]
        self.thorvg_lib.tvg_engine_version.restype = Result
        major = ctypes.c_uint32()
        minor = ctypes.c_uint32()
        micro = ctypes.c_uint32()
        version = ctypes.c_char_p()
        result = self.thorvg_lib.tvg_engine_version(
            ctypes.pointer(major),
            ctypes.pointer(minor),
            ctypes.pointer(micro),
            ctypes.pointer(version),
        )
        if version.value is not None:
            v = version.value.decode("utf-8")
        else:
            v = None
        return result, major.value, minor.value, micro.value, v
