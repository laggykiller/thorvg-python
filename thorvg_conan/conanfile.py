import os

from conan import ConanFile
from conan.tools.apple import fix_apple_shared_install_name
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get, rmdir
from conan.tools.gnu import PkgConfigDeps
from conan.tools.layout import basic_layout
from conan.tools.meson import Meson, MesonToolchain
from conan.tools.microsoft import is_msvc

required_conan_version = ">=2.4 "


class ThorvgConan(ConanFile):
    name = "thorvg"
    description = "A production-ready C++ vector graphics engine supporting SVG and Lottie formats, featuring advanced rendering backends such as WebGPU for high-performance graphics."
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://www.thorvg.org/"
    topics = ("svg", "lottie", "animation", "graphics", "rendering")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "with_engines": ["ANY"],
        "with_partial": [True, False],
        "with_loaders": ["ANY"],
        "with_savers": ["ANY"],
        "with_threads": [True, False],
        "with_simd": [True, False],
        "with_bindings": [False, "capi"],
        "with_file": [True, False],
        "with_extra": ["ANY"],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "with_engines": "cpu",
        "with_partial": True,
        "with_loaders": "all",
        "with_savers": "all",
        "with_threads": True,
        "with_simd": False,
        "with_bindings": "capi",
        "with_file": True,
        "with_extra": "lottie_exp",
    }
    # See more here: https://github.com/thorvg/thorvg/blob/main/meson_options.txt
    options_description = {
        "with_engines": "Enable Rasterizer Engine in thorvg",
        "with_partial": "Enable Partial Rendering in thorvg",
        "with_loaders": "Enable File Loaders in thorvg",
        "with_savers": "Enable File Savers in thorvg",
        "with_threads": "Enable the multi-threading task scheduler in thorvg",
        "with_simd": "Enable CPU Vectorization(SIMD) in thorvg",
        "with_bindings": "Enable API bindings",
        "with_file": "Enable File IO calls in thorvg",
        "with_extra": "Enable support for extra options",
    }
    implements = ["auto_shared_fpic"]

    def layout(self):
        basic_layout(self, src_folder="src")

    def validate(self):
        check_min_cppstd(self, 14)

    def requirements(self):
        loaders_opt = str(self.options.with_loaders).split(",")
        if "all" in loaders_opt or "jpg" in loaders_opt:
            self.requires("libjpeg-turbo/[>=3.0.2 <4]")
        if "all" in loaders_opt or "png" in loaders_opt:
            self.requires("libpng/[>=1.6 <2]")
        if "all" in loaders_opt or "webp" in loaders_opt:
            self.requires("libwebp/[>=1.3.2 <2]")

        engines_opt = str(self.options.with_engines).split(",")
        if self.settings.os == "Linux" and ("all" in engines_opt or "gl" in engines_opt):
            self.requires("opengl/system")

    def build_requirements(self):
        self.tool_requires("meson/[>=1.2.3 <2]")
        if not self.conf.get("tools.gnu:pkg_config", default=False, check_type=str):
            self.tool_requires("pkgconf/[>=2.2 <3]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = MesonToolchain(self, backend=("vs" if is_msvc(self) else None))
        tc.project_options["engines"] = str(self.options.with_engines)
        tc.project_options["partial"] = str(self.options.with_partial)
        tc.project_options["loaders"] = str(self.options.with_loaders)
        tc.project_options["savers"] = str(self.options.with_savers)
        tc.project_options["threads"] = str(self.options.with_threads)
        tc.project_options["simd"] = str(self.options.with_simd)
        tc.project_options["bindings"] = str(self.options.with_bindings)
        tc.project_options["tests"] = "false"
        tc.project_options["log"] = self.settings.get_safe("build_type") == "Debug"
        tc.project_options["file"] = str(self.options.with_file)
        tc.project_options["extra"] = str(self.options.with_extra)
        tc.project_options["strip"] = "false"

        tc.generate()
        tc = PkgConfigDeps(self)
        tc.generate()

    def build(self):
        meson = Meson(self)
        meson.configure()
        meson.build()

    def package(self):
        copy(self, pattern="LICENSE", dst=os.path.join(self.package_folder, "licenses"), src=self.source_folder)
        meson = Meson(self)
        meson.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        fix_apple_shared_install_name(self)

    def package_info(self):
        self.cpp_info.libs = ["thorvg-1"]
        self.cpp_info.includedirs = [os.path.join("include", "thorvg-1")]
        self.cpp_info.set_property("pkg_config_name", "thorvg-1")
        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs = ["pthread"]
        if not self.options.shared:
            self.cpp_info.defines = ["TVG_STATIC"]