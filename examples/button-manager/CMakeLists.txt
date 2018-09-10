cmake_minimum_required(VERSION 3.0)

set(CMAKE_CXX_STANDARD 11)

add_executable(
  button-manager
  button-manager.cc
)

target_link_libraries(
  button-manager
  adk-ipc
  ${PROCESS_CPP_LIBRARIES}
  ${CMAKE_THREAD_LIBS_INIT}
)

install(
  TARGETS button-manager
  DESTINATION ${CMAKE_INSTALL_LIBEXECDIR}/examples/button-manager/
)
