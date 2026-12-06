# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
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

# require C++20 for the native targets; do not fall back to an earlier standard
# AUTOMOC generates Qt meta-object code for QObject and plugin declarations
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

# Extra CMake Modules supplies KDE-specific build and installation conventions
# locate its package configuration and extend the module search path
find_package(ECM 6.0 REQUIRED NO_MODULE)
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
# establish KDE install directories before Qt can initialize GNUInstallDirs
include(KDEInstallDirs6)
find_package(Qt6 REQUIRED COMPONENTS Core DBus Widgets)

# build one compositor variant per configuration; Wayland is the default
# the optional native-X11 effect is not required for XWayland window closure
# select the installed SDK by default; exact overrides reproduce test baselines
# keep imported target, plugin directory and runtime compositor name consistent
option(JOETOO_KWIN_X11 "Build for the separate kwin-x11 compositor" OFF)
option(JOETOO_KWIN_X11_BUILD_HELPER "Also build the helper for native-X11 development" OFF)
set(JOETOO_KWIN_SDK_VERSION "AUTO" CACHE STRING "Installed SDK (AUTO or exact version)")
set(JOETOO_KWIN_PACKAGE "AUTO" CACHE STRING "Installed Gentoo KWin CPV (AUTO or exact CPV)")
if(JOETOO_KWIN_X11)
    set(sdk KWinX11)
    set(kwin_target KWinX11::kwin)
    set(effect_namespace kwin-x11)
    set(compositor_binary kwin_x11)
    set(package kde-plasma/kwin-x11)
    set(record_name kwin-x11.json)
else()
    set(sdk KWin)
    set(kwin_target KWin::kwin)
    set(effect_namespace kwin)
    set(compositor_binary kwin_wayland)
    set(package kde-plasma/kwin)
    set(record_name kwin-wayland.json)
endif()
set(version_pattern "^[0-9]+[.][0-9]+[.][0-9]+([.][0-9]+)?$")
if(JOETOO_KWIN_SDK_VERSION STREQUAL "AUTO")
    find_package(${sdk} CONFIG REQUIRED)
elseif(JOETOO_KWIN_SDK_VERSION MATCHES "${version_pattern}")
    find_package(${sdk} ${JOETOO_KWIN_SDK_VERSION} EXACT CONFIG REQUIRED)
else()
    message(FATAL_ERROR "JOETOO_KWIN_SDK_VERSION must be AUTO or an exact numeric version")
endif()
set(sdk_version "${${sdk}_VERSION}")
if(NOT sdk_version MATCHES "${version_pattern}")
    message(FATAL_ERROR "Cannot establish actual ${sdk} SDK version: ${sdk_version}")
endif()

# capture the complete Gentoo package revision from the build dependency root;
# native development queries the host VDB; the ebuild may supply an exact CPV
if(JOETOO_KWIN_PACKAGE STREQUAL "AUTO")
    if(CMAKE_CROSSCOMPILING)
        message(FATAL_ERROR "Cross-build requires JOETOO_KWIN_PACKAGE from the target dependency root")
    endif()
    find_program(QLIST_EXECUTABLE qlist REQUIRED)
    execute_process(COMMAND "${QLIST_EXECUTABLE}" -IveC --root / "${package}"
        RESULT_VARIABLE query_result OUTPUT_VARIABLE package_cpv
        OUTPUT_STRIP_TRAILING_WHITESPACE TIMEOUT 5)
    if(NOT query_result STREQUAL "0")
        message(FATAL_ERROR "Cannot determine installed ${package} CPV")
    endif()
else()
    set(package_cpv "${JOETOO_KWIN_PACKAGE}")
endif()
# reject ambiguous queries, unrelated package names and SDK/VDB disagreement
string(REGEX REPLACE "-r[0-9]+$" "" package_base "${package_cpv}")
if(NOT package_base STREQUAL "${package}-${sdk_version}")
    message(FATAL_ERROR "${sdk} ${sdk_version} disagrees with package identity '${package_cpv}'")
endif()
message(STATUS "joetoo-kwin: ${compositor_binary}; SDK ${sdk_version}; ${package_cpv}")

# generated provenance is package data, not an administrator setting or source input
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/${record_name}"
    "{\n  \"schema\": 1,\n  \"compositor\": \"${compositor_binary}\",\n"
    "  \"sdk\": \"${sdk}\",\n  \"sdk_version\": \"${sdk_version}\",\n"
    "  \"package\": \"${package_cpv}\"\n}\n")

# obtain XCB include/link requirements from its pkg-config metadata
# the imported target carries those requirements to both native targets
find_package(PkgConfig REQUIRED)
pkg_check_modules(XCB REQUIRED IMPORTED_TARGET xcb)

# Wayland always builds the common XCB helper, including XWayland support;
# standalone native-X11 development may explicitly build and install a copy
if(NOT JOETOO_KWIN_X11 OR JOETOO_KWIN_X11_BUILD_HELPER)
    add_executable(joetoo-kwin-close-x11 x11.cpp)
    target_link_libraries(joetoo-kwin-close-x11 PRIVATE PkgConfig::XCB)
    install(TARGETS joetoo-kwin-close-x11 DESTINATION ${KDE_INSTALL_LIBEXECDIR})
endif()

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

# install the selected plugin with its own provenance; the production Wayland
# configuration owns the common helper. DESTDIR must not enter runtime paths.
install(TARGETS joetoo_managed_close DESTINATION ${KDE_INSTALL_PLUGINDIR}/${effect_namespace}/effects/plugins)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/${record_name}"
    DESTINATION ${KDE_INSTALL_DATADIR}/joetoo-kwin/build-info)
