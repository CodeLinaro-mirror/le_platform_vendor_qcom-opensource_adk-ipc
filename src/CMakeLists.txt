cmake_minimum_required(VERSION 3.0)

link_directories(${DBUSCPP_LIBRARY_DIRS})

add_library (
  adk-ipc SHARED

  serviceemitter.cc
  servicelistener.cc
  session-bus.cc
)

target_link_libraries(
  adk-ipc

  ${DBUSCPP_LIBRARIES}
)

target_include_directories(
  adk-ipc PUBLIC

  ${DBUSCPP_INCLUDE_DIRS}
  ../include
)

install(
  TARGETS adk-ipc
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  PUBLIC_HEADER DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
)
