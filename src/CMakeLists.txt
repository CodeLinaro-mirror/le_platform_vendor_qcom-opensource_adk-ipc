cmake_minimum_required(VERSION 3.0)

link_directories(${SDBUSCPP_LIBRARY_DIRS})

add_library (
  adk-ipc SHARED

  serviceemitter.cc
  servicelistener.cc
)

target_link_libraries(
  adk-ipc

  ${SDBUSCPP_LIBRARIES}
)

target_include_directories(
  adk-ipc PUBLIC

  ${SDBUSCPP_INCLUDE_DIRS}
  ../include
)

install(
  TARGETS adk-ipc
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  PUBLIC_HEADER DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
)
