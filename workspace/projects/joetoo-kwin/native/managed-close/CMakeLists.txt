# native managed-close build configuration for joetoo-kwin
# builds a KWin effect module and the disposable XCB close helper from source;
# select the compositor SDK at configure time; use separate build directories
# configuration and compilation do not install or load either component
# install rules below describe package destinations; loading the effect is a
# separate runtime operation
# establish the supported CMake policy baseline and C++ project identity
# the native subproject version is distinct from the joetoo-kwin release version
cmake_minimum_required(VERSION 3.25)
project(joetoo_managed_close VERSION 1.0 LANGUAGES CXX)

# request C++20 for the native targets; the compiler may already default to it
# AUTOMOC generates Qt meta-object code for QObject and plugin declarations
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_AUTOMOC ON)

# Extra CMake Modules supplies KDE-specific build and installation conventions
# locate its package configuration and extend the module search path
find_package(ECM REQUIRED NO_MODULE)
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
# locate Qt components used by the effect and its KWin dependency graph
# use KDE install-directory variables for platform-specific destination paths
find_package(Qt6 REQUIRED COMPONENTS Core DBus Widgets)
include(KDEInstallDirs6)

# build one compositor variant per configuration; Wayland is the default
# the optional native-X11 effect is not required for XWayland window closure
# the effect uses version-sensitive KWin C++ interfaces; require the exact SDK
# keep imported target, plugin directory and runtime compositor name consistent
option(JOETOO_KWIN_X11 "Build for the separate kwin-x11 compositor" OFF)
if(JOETOO_KWIN_X11)
    find_package(KWinX11 6.7.6 EXACT REQUIRED)
    set(kwin_target KWinX11::kwin)
    set(effect_namespace kwin-x11)
    set(compositor_binary kwin_x11)
else()
    find_package(KWin 6.7.6 EXACT REQUIRED)
    set(kwin_target KWin::kwin)
    set(effect_namespace kwin)
    set(compositor_binary kwin_wayland)
endif()

# obtain XCB include/link requirements from its pkg-config metadata
# the imported target carries those requirements to both native targets
find_package(PkgConfig REQUIRED)
pkg_check_modules(XCB REQUIRED IMPORTED_TARGET xcb)

# the same standalone XCB helper is built for either compositor variant
# it implements the bounded, credential-gated WM_DELETE_WINDOW protocol
add_executable(joetoo-kwin-close-x11 x11.cpp)
target_link_libraries(joetoo-kwin-close-x11 PRIVATE PkgConfig::XCB)

# build a loadable KWin effect, not a library for ordinary application linkage
# omit the usual lib prefix to match the intended plugin filename
add_library(joetoo_managed_close MODULE adapter.cpp)
set_target_properties(joetoo_managed_close PROPERTIES PREFIX "")
target_link_libraries(joetoo_managed_close PRIVATE ${kwin_target} Qt6::DBus PkgConfig::XCB)

# embed the expected compositor executable name for the factory support check
# and the absolute installed helper path for QProcess; neither is a staging path
target_compile_definitions(joetoo_managed_close PRIVATE
    JOETOO_COMPOSITOR_BINARY="${compositor_binary}"
    JOETOO_CLOSE_HELPER="${KDE_INSTALL_FULL_LIBEXECDIR}/joetoo-kwin-close-x11")

# install the effect under the selected compositor plugin namespace
# both configurations name the same helper destination; packaging must avoid
# installing conflicting copies when building both variants
# relative destinations follow the configured prefix; DESTDIR can stage files
# without changing the compiled runtime helper path
install(TARGETS joetoo_managed_close DESTINATION ${KDE_INSTALL_PLUGINDIR}/${effect_namespace}/effects/plugins)
install(TARGETS joetoo-kwin-close-x11 DESTINATION ${KDE_INSTALL_LIBEXECDIR})
