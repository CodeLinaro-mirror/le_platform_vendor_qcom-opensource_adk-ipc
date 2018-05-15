cmake_minimum_required (VERSION 3.1)

project(adk-ipc VERSION 0.1)

set(CMAKE_CXX_STANDARD 11)

include(GNUInstallDirs)

find_package(PkgConfig REQUIRED)

pkg_check_modules(DBUSCPP dbus-cpp>=5.0 REQUIRED)
message("Include Dirs: ${DBUSCPP_INCLUDE_DIRS}")

option(WITH_IPC_EXAMPLES     "Set to ON to build adk-ipc/examples binaries"        OFF )
option(WITH_TESTS            "Enable building / running of tests"                   ON)

add_subdirectory(src)
add_subdirectory(include)
add_subdirectory(tools)

if (WITH_IPC_EXAMPLES)
  add_subdirectory(examples)
endif (WITH_IPC_EXAMPLES)

if (WITH_TESTS)
  add_subdirectory(test)
endif(WITH_TESTS)

configure_file(
  adk-ipc.pc.in
  adk-ipc.pc
  @ONLY
)

install(
  FILES ${CMAKE_CURRENT_BINARY_DIR}/adk-ipc.pc
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/pkgconfig
)
