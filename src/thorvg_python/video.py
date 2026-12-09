import ctypes

from .base import PaintPointer, Result, VideoPointer
from .engine import Engine
from .paint import Paint
from .paint.picture import Picture


class Video(Paint):
    """A module for controlling video playback.

    The module enables control of video playback features.
    """

    def __init__(self, engine: Engine):
        self.engine = engine
        self.thorvg_lib = engine.thorvg_lib
        self._video = self._new()

    def _new(self) -> VideoPointer:
        """Creates a new video playback.

        Note that you need not call this method as it is auto called when initializing ``Video()``.

        :return: A new video object.
        :rtype: thorvg_python.base.VideoPointer

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_new.restype = VideoPointer
        return self.thorvg_lib.tvg_video_new()

    def _del(self) -> Result:
        """Releases the given video object and its resources.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_del.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_del.restype = Result
        return self.thorvg_lib.tvg_video_del(self._video)

    def get_picture(self) -> Picture:
        """Retrieves the picture instance associated with this video object.

        This function provides access to the internal picture used by the video object
        for rendering video frames. After obtaining the picture, it can be added to a canvas
        enabling control over video frames with this Video object.

        :return: A picture instance representing the visual content of the video.

        .. warning::
            The picture instance is owned by the video object and should not be deleted manually.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_picture.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_picture.restype = PaintPointer
        return Picture(
            self.engine,
            self.thorvg_lib.tvg_video_get_picture(self._video),
        )

    def play(self) -> Result:
        """Starts or resumes playback.

        :return: Result.INSUFFICIENT_CONDITION If the video is not loaded.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_play.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_play.restype = Result
        return self.thorvg_lib.tvg_video_play(self._video)

    def pause(self) -> Result:
        """Pauses playback while keeping the current position.

        :return: Result.INSUFFICIENT_CONDITION If the video is not started playing.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_pause.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_pause.restype = Result
        return self.thorvg_lib.tvg_video_pause(self._video)

    def stop(self) -> Result:
        """Stops playback and rewinds to the start.

        :return: Result.INSUFFICIENT_CONDITION If the video is not loaded.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_stop.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_stop.restype = Result
        return self.thorvg_lib.tvg_video_stop(self._video)

    def seek(self, seconds: float) -> Result:
        """Sets the playback position.

        :param float seconds: The target playback position in seconds.

        :return:
            - Result.INSUFFICIENT_CONDITION If the video is not loaded.
            - Result.INVALID_ARGUMENT If ``seconds`` is out of range.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_seek.argtypes = [VideoPointer, ctypes.c_float]
        self.thorvg_lib.tvg_video_seek.restype = Result
        return self.thorvg_lib.tvg_video_seek(self._video, seconds)

    def set_loop(self, on: bool) -> Result:
        """Enables or disables repeated playback.

        :param bool on: ``True`` to repeat playback, ``False`` to play once. The initial value is ``False``.

        :return:
            - Result.INSUFFICIENT_CONDITION If the video is not loaded.
            - Result.INVALID_ARGUMENT If ``seconds`` is out of range.

        .. seealso:: Video.set_loop()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_set_loop.argtypes = [VideoPointer, ctypes.c_bool]
        self.thorvg_lib.tvg_video_set_loop.restype = Result
        return self.thorvg_lib.tvg_video_set_loop(self._video, on)

    def get_loop(self) -> bool:
        """Retrieves whether repeated playback is enabled.

        :return: ``True`` if repeated playback is enabled, ``False`` otherwise.

        .. seealso:: Video.get_loop()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_loop.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_loop.restype = ctypes.c_bool
        return self.thorvg_lib.tvg_video_get_loop(self._video)

    def set_volume(self, volume: float) -> Result:
        """Sets the audio volume level.

        :param float seconds: The audio volume level in the range [0.0, 1.0]. The initial value is ``1.0``.

        :return:
            - Result.INVALID_ARGUMENT If ``volume`` is out of range.
            - Result.INSUFFICIENT_CONDITION If the video is not loaded.

        .. seealso:: Video.get_volume()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_set_volume.argtypes = [VideoPointer, ctypes.c_float]
        self.thorvg_lib.tvg_video_set_volume.restype = Result
        return self.thorvg_lib.tvg_video_set_volume(self._video, volume)

    def get_volume(self) -> float:
        """Retrieves the current audio volume level.

        :return: The current audio volume level in the range [0.0, 1.0].

        .. seealso:: Video.set_volume()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_volume.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_volume.restype = ctypes.c_float
        return self.thorvg_lib.tvg_video_get_volume(self._video)

    def set_mute(self, on: bool) -> Result:
        """Mutes or unmutes the audio without changing the volume level.

        :param bool on: ``True`` to mute the audio, ``False`` to unmute. The initial value is ``False``.

        :return: Result.INSUFFICIENT_CONDITION If the video is not loaded.

        .. seealso:: Video.get_muted()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_set_mute.argtypes = [VideoPointer, ctypes.c_bool]
        self.thorvg_lib.tvg_video_set_mute.restype = Result
        return self.thorvg_lib.tvg_video_set_mute(self._video, on)

    def get_muted(self) -> bool:
        """Retrieves whether the audio is currently muted.

        :return: ``True`` if the audio is muted, ``False`` otherwise.

        .. seealso:: Video.set_mute()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_muted.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_muted.restype = ctypes.c_bool
        return self.thorvg_lib.tvg_video_get_muted(self._video)

    def get_time(self) -> float:
        """Retrieves the current playback position.

        :return: The current playback position in seconds.

        .. seealso:: Video.seek()
        .. seealso:: Video.get_duration()
        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_time.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_time.restype = ctypes.c_float
        return self.thorvg_lib.tvg_video_get_time(self._video)

    def get_duration(self) -> float:
        """Retrieves the total duration of the video.

        :return: The total duration in seconds.

        .. note::
            Experimental API
        """
        self.thorvg_lib.tvg_video_get_duration.argtypes = [VideoPointer]
        self.thorvg_lib.tvg_video_get_duration.restype = ctypes.c_float
        return self.thorvg_lib.tvg_video_get_duration(self._video)
