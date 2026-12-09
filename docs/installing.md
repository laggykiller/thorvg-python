# Installing

Note that thorvg is included in the wheel package, you need not install libthorvg.
Currently bundling ThorVG 1.1.4

To install, run the following:
```bash
pip3 install thorvg-python
```

`Pillow` is optional dependency. It is required for `SwCanvas.get_pillow()`. To also install Pillow, run:
```bash
pip3 install thorvg-python[full]
```