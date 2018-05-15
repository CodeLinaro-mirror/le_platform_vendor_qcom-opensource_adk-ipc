cmake_minimum_required(VERSION 3.0)

project(adk-ipc-examples)

pkg_check_modules(PROCESS_CPP process-cpp)

find_package(Threads REQUIRED)

option(USE_DBUS_CPP "Requires dbus-cpp5 library for the build" ON)

include_directories(
  ../include
)


if(USE_DBUS_CPP)
  add_subdirectory(rules-manager)
  add_subdirectory(button-manager)
  add_subdirectory(led-manager)
endif()



