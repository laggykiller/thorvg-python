from __future__ import annotations

import ctypes
from typing import Callable

from ..base import AnimationPointer, Result
from ..engine import Engine
from . import Animation


class AudioInfo(ctypes.Structure):
    _fields_ = [
        ("src", ctypes.POINTER(ctypes.c_char)),
        ("mimeType", ctypes.POINTER(ctypes.c_char)),
        ("size", ctypes.c_uint32),
        ("offset", ctypes.c_float),
        ("volume", ctypes.c_float),
        ("active", ctypes.c_bool),
        ("embedded", ctypes.c_bool),
    ]

    # src: str  #: Audio source: a file path/URL or embedded raw bytes.
    # mimeType: str  #: MIME type string; valid when ``embedded``; may be ``None``.
    # size: int  #: Embedded data size in bytes; valid when ``embedded``.
    # offset: float  #: Position within the audio file in seconds; valid when ``active``.
    # volume: float  #: Volume [0, 100]; valid when ``active``.
    # active: bool  #: ``True`` while the layer is within its playback range.
    # embedded: bool  #: ``True`` if @p src points to embedded audio data; ``False`` if it is a file path or URL.


"""Callback invoked to provide audio playback information for a Lottie animation.

Applications can use this callback to synchronize external audio
playback with the animation timeline.

:param AudioInfo info: Audio information for the current timeline state.
:param bytes data: User data specified when registering the callback.

.. seealso:: LottieAnimation.set_audio_resolver()
.. note::
    Experimental API
"""
AudioResolverType = ctypes.CFUNCTYPE(None, ctypes.POINTER(AudioInfo), ctypes.c_void_p)


class LottieAnimation(Animation):
    """
    LottieAnimation Extension API

    A module for manipulation of the scene tree

    This module helps to control the scene tree.
    """

    def __init__(self, engine: Engine, animation: AnimationPointer | None = None):
        self.engine = engine
        self.thorvg_lib = engine.thorvg_lib
        if animation is None:
            self._animation = self._new()
        else:
            self._animation = animation

    def new(self) -> AnimationPointer:
        """Creates a new LottieAnimation object.

        :return: AnimationPointer A new Lottie AnimationPointer object.
        :rtype: thorvg_python.base.AnimationPointer

        .. versionadded:: 0.15
        """
        self.thorvg_lib.tvg_lottie_animation_new.restype = AnimationPointer
        return self.thorvg_lib.tvg_lottie_animation_new()

    def gen_slot(
        self,
        slot: str,
    ) -> int:
        """Generates a new slot from the given slot data.

        :param str slot: The Lottie slot data in JSON format.

        :return: The generated slot ID when successful, 0 otherwise.
        :rtype: int

        .. versionadded:: 1.0
        """
        slot_bytes = slot.encode() + b"\x00"
        slot_arr_type = ctypes.c_char * len(slot_bytes)

        self.thorvg_lib.tvg_lottie_animation_gen_slot.argtypes = [
            AnimationPointer,
            ctypes.POINTER(slot_arr_type),
        ]
        self.thorvg_lib.tvg_lottie_animation_gen_slot.restype = ctypes.c_uint32
        return self.thorvg_lib.tvg_lottie_animation_gen_slot(
            self._animation,
            ctypes.pointer(slot_arr_type.from_buffer_copy(slot_bytes)),
        )

    def apply_slot(
        self,
        _id: int,
    ) -> Result:
        """Applies a previously generated slot to the animation.

        :param int _id: The ID of the slot to apply, or 0 to reset all slots.

        :return:
            - Result.INSUFFICIENT_CONDITION In case the animation is not loaded.
            - Result.INVALID_ARGUMENT When the given ``_id`` is invalid
            - Result.NOT_SUPPORTED The Lottie Animation is not supported.
        :rtype: thorvg_python.base.Result

        .. versionadded:: 1.0
        """
        self.thorvg_lib.tvg_lottie_animation_apply_slot.argtypes = [
            AnimationPointer,
            ctypes.c_uint32,
        ]
        self.thorvg_lib.tvg_lottie_animation_apply_slot.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_apply_slot(
            self._animation,
            ctypes.c_uint32(_id),
        )

    def del_slot(
        self,
        _id: int,
    ) -> Result:
        """Deletes a previously generated slot.

        :param _id: The ID of the slot to delete.

        :return:
            - Result.INSUFFICIENT_CONDITION In case the animation is not loaded or the slot ID is invalid.
            - Result.NOT_SUPPORTED The Lottie Animation is not supported.
        :rtype: thorvg_python.base.Result

        .. note::
            This function should be paired with gen.
        .. seealso:: LottieAnimation.gen_slot()
        .. versionadded:: 1.0
        """
        self.thorvg_lib.tvg_lottie_animation_del_slot.argtypes = [
            AnimationPointer,
            ctypes.c_uint32,
        ]
        self.thorvg_lib.tvg_lottie_animation_del_slot.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_del_slot(
            self._animation,
            ctypes.c_uint32(_id),
        )

    def set_marker(
        self,
        marker: str,
    ) -> Result:
        """Specifies a segment by marker.

        :param str marker: The name of the segment marker.

        :return:
            - Result.INSUFFICIENT_CONDITION In case the animation is not loaded.
            - Result.INVALID_ARGUMENT When the given ``marker`` is invalid.
            - Result.NOT_SUPPORTED The Lottie Animation is not supported.
        :rtype: thorvg_python.base.Result

        .. note::
            Experimental API
        """
        marker_bytes = marker.encode() + b"\x00"
        marker_arr_type = ctypes.c_char * len(marker_bytes)
        marker_arr = marker_arr_type.from_buffer_copy(marker_bytes)
        self.thorvg_lib.tvg_lottie_animation_set_marker.argtypes = [
            AnimationPointer,
            ctypes.POINTER(marker_arr_type),
        ]
        self.thorvg_lib.tvg_lottie_animation_set_marker.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_set_marker(
            self._animation,
            ctypes.pointer(marker_arr),
        )

    def get_markers_cnt(
        self,
    ) -> tuple[Result, int]:
        """Gets the marker count of the animation.

        :rtype: thorvg_python.base.Result
        :return: The count value of the markers.
        :rtype: int

        .. note::
            Experimental API
        """
        cnt = ctypes.c_uint32()
        self.thorvg_lib.tvg_lottie_animation_get_markers_cnt.argtypes = [
            AnimationPointer,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self.thorvg_lib.tvg_lottie_animation_get_markers_cnt.restype = Result
        result = self.thorvg_lib.tvg_lottie_animation_get_markers_cnt(
            self._animation,
            ctypes.pointer(cnt),
        )
        return result, cnt.value

    def get_marker(
        self,
        idx: int,
    ) -> tuple[Result, str | None, float, float]:
        """Retrieves marker information by index.

        :param int idx: The index of the animation marker, starts from 0.

        :return:
            - Result.INVALID_ARGUMENT If ``idx`` is out of range.
            - Result.INSUFFICIENT_CONDITION In case the animation is not loaded.
        :rtyle: Result
        :return: The marker name.
        :rtype: Optional[str]
        :return: The marker's starting frame.
        :rtype: float
        :return: The marker's ending frame.
        :rtype: float

        .. seealso:: LottieAnimation.get_markers.cnt()
        .. versionadded:: 1.1
        """
        name = ctypes.c_char_p()
        begin = ctypes.c_float()
        end = ctypes.c_float()
        self.thorvg_lib.tvg_lottie_animation_get_marker.argtypes = [
            AnimationPointer,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_char_p),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
        ]
        self.thorvg_lib.tvg_lottie_animation_get_marker.restype = Result
        result = self.thorvg_lib.tvg_lottie_animation_get_marker(
            self._animation,
            ctypes.c_uint32(idx),
            ctypes.pointer(name),
            ctypes.pointer(begin),
            ctypes.pointer(end),
        )
        if name.value is not None:
            _name = name.value.decode("utf-8")
        else:
            _name = None
        return result, _name, begin.value, end.value

    def get_marker_info(self, idx: int) -> tuple[Result, str | None, float, float]:
        """Retrieves marker information by index

        :param int idx: The zero-based index of the animation marker.

        :return:
            Result.INVALID_ARGUMENT if ``idx`` is out of range.
            Result.INSUFFICIENT_CONDITION In case the animation is not loaded.
        :rtype: Result
        :return: The marker name.
        :rtype: Optional[str]
        :return: The marker's starting frame.
        :rtype: float
        :return: The marker's ending frame.
        :rtype: float

        .. seealso:: LottieAnimation.get_markers_cnt()
        .. note::
            Experimental API
        """
        name = ctypes.c_char_p()
        begin = ctypes.c_float()
        end = ctypes.c_float()
        self.thorvg_lib.tvg_lottie_animation_get_marker_info.argtypes = [
            AnimationPointer,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_char_p),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
        ]
        self.thorvg_lib.tvg_lottie_animation_get_marker_info.restype = Result
        result = self.thorvg_lib.tvg_lottie_animation_get_marker_info(
            self._animation,
            ctypes.c_uint32(idx),
            ctypes.pointer(name),
            ctypes.pointer(begin),
            ctypes.pointer(end),
        )
        if name.value is not None:
            _name = name.value.decode("utf-8")
        else:
            _name = None
        return result, _name, begin.value, end.value

    def tween(self, _from: float, to: float, progress: float) -> Result:
        """Interpolates between two frames over a specified duration.

        This method performs tweening, a process of generating intermediate frame
        between ``_from`` and ``to`` based on the given ``progress``.

        :param _from: The start frame number of the interpolation.
        :param to: The end frame number of the interpolation.
        :param progress: The current progress of the interpolation (range: 0.0 to 1.0).

        :return: Result.INSUFFICIENT_CONDITION In case the animation is not loaded.
        :rtype: thorvg_python.base.Result

        .. versionadded:: 1.0
        """
        self.thorvg_lib.tvg_lottie_animation_tween.argtypes = [
            AnimationPointer,
            ctypes.c_float,
            ctypes.c_float,
            ctypes.c_float,
        ]
        self.thorvg_lib.tvg_lottie_animation_tween.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_tween(
            self._animation,
            ctypes.c_float(_from),
            ctypes.c_float(to),
            ctypes.c_float(progress),
        )

    def tween_to(self, to: float) -> Result:
        """Sets the target frame for dynamic tweening.

        This method starts a dynamic interpolation from the current animation frame
        toward ``to``. Use ``LottieAnimation.tween_go()`` to update the interpolation progress.

        :param to: The target frame number of the interpolation.

        :return: Result.INSUFFICIENT_CONDITION If the animation is not loaded.
        :rtype: thorvg_python.base.Result

        .. note::
            The dynamic tweening set by this method is discarded when ``Animation.set_frame()``
            or ``LottieAnimation.tween()`` is called.
        .. seealso:: LottieAnimation.tween_go()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_lottie_animation_tween_to.argtypes = [
            AnimationPointer,
            ctypes.c_float,
        ]
        self.thorvg_lib.tvg_lottie_animation_tween_to.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_tween_to(
            self._animation,
            ctypes.c_float(to),
        )

    def tween_go(self, progress: float) -> Result:
        """Updates the current tween toward the target frame.

        This method advances the interpolation started by ``LottieAnimation.tween_to()`` using the
        given ``progress`` value.

        :param progress: The current progress of the interpolation (range: 0.0 to 1.0).

        :return:
            - Result.INSUFFICIENT_CONDITION If the animation is not loaded.
            - Result.INSUFFICIENT_CONDITION If ``LottieAnimation.tween_to()`` has not been called.
        :rtype: thorvg_python.base.Result

        .. seealso:: LottieAnimation.tween_to()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_lottie_animation_tween_go.argtypes = [
            AnimationPointer,
            ctypes.c_float,
        ]
        self.thorvg_lib.tvg_lottie_animation_tween_go.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_tween_go(
            self._animation,
            ctypes.c_float(progress),
        )

    def set_quality(self, value: int) -> Result:
        """Sets the quality level for Lottie effects.

        This function controls the rendering quality of effects like blur, shadows, etc.
        Lower values prioritize performance while higher values prioritize quality.

        :param int value: The quality level (0-100). 0 represents lowest quality/best performance,
            100 represents highest quality/lowest performance, the initial value is 50.

        :return: Result.INSUFFICIENT_CONDITION If the animation is not loaded.
        :rtype: thorvg_python.base.Result

        .. note::
            This option is used as a hint; its behavior heavily depends on the render backend.

        .. versionadded:: 1.0
        """
        self.thorvg_lib.tvg_lottie_animation_set_quality.argtypes = [
            AnimationPointer,
            ctypes.c_uint8,
        ]
        self.thorvg_lib.tvg_lottie_animation_set_quality.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_set_quality(
            self._animation,
            ctypes.c_uint8(value),
        )

    def expressions_supported(self) -> bool:
        """Checks whether Lottie expressions are supported.

        :return: ``True`` if expression support is enabled in this build, otherwise ``False``.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_lottie_animation_expressions_supported.argtypes = []
        self.thorvg_lib.tvg_lottie_animation_expressions_supported.restype = (
            ctypes.c_bool
        )
        return self.thorvg_lib.tvg_lottie_animation_expressions_supported()

    def set_audio_resolver(
        self,
        resolver: Callable[[ctypes._Pointer[AudioInfo], ctypes.c_void_p], None],  # type: ignore
        data: bytes,
    ) -> Result:
        """Sets the audio resolver callback for Lottie audio layers.

        The resolver is invoked whenever the playback state of an audio layer changes.
        It allows applications to synchronize audio playback with the animation timeline.

        :param Callable[[AudioInfoPointer, ctypes.c_void_p], None]
        :param bytes data: User data passed to ``resolver``

        :return: Result.INSUFFICIENT_CONDITION The animation has not been loaded.

        .. note::
            To disable audio notifications, pass @c nullptr as @p resolver.
        .. note::
            Experimental API.

        .. seealso:: AudioResolverType
        """
        self.thorvg_lib.tvg_lottie_animation_set_audio_resolver.argtypes = [
            AnimationPointer,
            AudioResolverType,
            ctypes.c_void_p,
        ]
        self.thorvg_lib.tvg_lottie_animation_set_audio_resolver.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_set_audio_resolver(
            self._animation,
            resolver,
            ctypes.c_char_p(data),
        )

    def set_volume(self, volume: float) -> Result:
        """Sets the master playback volume of the Lottie animation.

        The specified volume is applied to all media assets in the animation.
        Each media asset preserves its own volume, and the effective playback
        volume is calculated by multiplying the master volume by the media
        asset's volume.

        A value of 1.0 preserves the original volume.
        A value of 0.0 mutes all media.
        Values greater than 1.0 amplify the playback volume.

        The recommended range is [0.0, 2.0].

        :param float volume: Master playback volume.

        :return: Result.INSUFFICIENT_CONDITION If the animation is not loaded.

        .. note::
            Experimental API

        .. seealso:: LottieAnimation.get_volume()
        """
        self.thorvg_lib.tvg_lottie_animation_set_volume.argtypes = [
            AnimationPointer,
            ctypes.c_float,
        ]
        self.thorvg_lib.tvg_lottie_animation_set_volume.restype = Result
        return self.thorvg_lib.tvg_lottie_animation_set_volume(
            self._animation,
            ctypes.c_float(volume),
        )

    def get_volume(self) -> float:
        """Retrieves the master playback volume of the Lottie animation.

        :return: The current master playback volume, otherwise 0 if the animation is invalid.

        .. note::
            Experimental API

        .. seealso:: LottieAnimation.set_volume()
        """
        self.thorvg_lib.tvg_lottie_animation_get_volume.argtypes = [
            AnimationPointer,
        ]
        self.thorvg_lib.tvg_lottie_animation_get_volume.restype = ctypes.c_float
        return self.thorvg_lib.tvg_lottie_animation_get_volume(
            self._animation,
        )
