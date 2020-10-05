cmake_minimum_required(VERSION 3.0)

project(adk-ipc-examples)

find_package(Threads REQUIRED)

option(USE_SDBUS_CPP "Requires sdbus-c++ library for the build" ON)

include_directories(
  ../include
)


if(USE_SDBUS_CPP)
  add_subdirectory(rules-manager)
  add_subdirectory(button-manager)
  add_subdirectory(led-manager)
endif()



