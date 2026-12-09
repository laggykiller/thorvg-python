from __future__ import annotations

import ctypes

from ..base import GradientPointer, Result
from ..engine import Engine
from . import Gradient


class ConicGradient(Gradient):
    """
    Conic Gradient API
    """

    def __init__(self, engine: Engine, grad: GradientPointer | None = None):
        self.engine = engine
        self.thorvg_lib = engine.thorvg_lib
        if grad is None:
            self._grad = self._new()
        else:
            self._grad = grad

    def _new(self) -> GradientPointer:
        """Creates a new conic gradient object.

        :return: A new conic gradient object.
        :rtype: thorvg_python.base.GradientPointer

        .. note::
            You need not call this method as it is auto called when initializing ``LinearGradient()``.
        """
        self.thorvg_lib.tvg_conic_gradient_new.restype = GradientPointer
        return self.thorvg_lib.tvg_conic_gradient_new()

    def set(
        self,
        cx: float,
        cy: float,
        angle: float,
    ) -> Result:
        """Sets the conic gradient attributes.

        The gradient sweeps a full turn clockwise around the center (``cx``, ``cy``), beginning at ``angle``.
        Color stop offsets from 0% to 100% map clockwise over one full turn from ``angle``.

        :param float cx: The horizontal coordinate of the center of the gradient.
        :param float cy: The vertical coordinate of the center of the gradient.
        :param float angle: The initial angle in degrees, measured clockwise from the 3 o'clock direction (positive x-axis).

        :rtype: thorvg_python.base.Result

        .. note::
            FillSpread options are ignored because the gradient always sweeps a full turn.
        .. note::
            Experimental API

        .. seealso:: ConicGradient.get()
        """
        self.thorvg_lib.tvg_conic_gradient_set.argtypes = [
            GradientPointer,
            ctypes.c_float,
            ctypes.c_float,
            ctypes.c_float,
        ]
        self.thorvg_lib.tvg_conic_gradient_set.restype = Result
        return self.thorvg_lib.tvg_conic_gradient_set(
            self._grad,
            ctypes.c_float(cx),
            ctypes.c_float(cy),
            ctypes.c_float(angle),
        )

    def get(self) -> tuple[Result, float, float, float]:
        """Gets the conic gradient attributes.

        :rtype: thorvg_python.base.Result
        :return: The horizontal coordinate of the center of the gradient.
        :rtype: float
        :return: The vertical coordinate of the center of the gradient.
        :rtype: float
        :return: The initial angle in degrees.
        :rtype: float

        .. note::
            Experimental API

        .. seealso:: ConicGradient.set()
        """
        cx = ctypes.c_float()
        cy = ctypes.c_float()
        angle = ctypes.c_float()
        self.thorvg_lib.tvg_conic_gradient_get.argtypes = [
            GradientPointer,
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
        ]
        self.thorvg_lib.tvg_conic_gradient_get.restype = Result
        result = self.thorvg_lib.tvg_conic_gradient_get(
            self._grad,
            ctypes.pointer(cx),
            ctypes.pointer(cy),
            ctypes.pointer(angle),
        )
        return result, cx.value, cy.value, angle.value
