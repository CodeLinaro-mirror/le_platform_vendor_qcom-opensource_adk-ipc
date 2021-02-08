cmake_minimum_required(VERSION 3.0)

set(CMAKE_CXX_STANDARD 17)

add_executable(
  led-manager
  led-manager.cc
)

target_link_libraries(
  led-manager
  adk-ipc
  ${CMAKE_THREAD_LIBS_INIT}  
)

install(
  TARGETS led-manager
  DESTINATION ${CMAKE_INSTALL_LIBEXECDIR}/examples/led-manager/
)
