cmake_minimum_required(VERSION 3.0)

project(adk-ipc-unit-tests)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -g -Wl,--no-as-needed -lpthread")

find_package(PkgConfig REQUIRED)
pkg_check_modules(PROCESS_CPP process-cpp)

find_package(GMock)
find_package(Threads)
find_package(GTest)

link_directories(${DBUSCPP_LIBRARY_DIRS})

if (GTEST_FOUND)
  include_directories (
     ${DBUS_INCLUDE_DIRS}
     ${Boost_INCLUDE_DIRS}
  ${GTEST_INCLUDE_DIRS}
     ${PROCESS_CPP_INCLUDE_DIRS}
   ${DBUSCPP_INCLUDE_DIRS}
#        ../include
#    ../src
  )

  add_executable(
    ${PROJECT_NAME}
    payload_tests.cc
  )
  
  target_link_libraries(
    ${PROJECT_NAME}
    ${DBUSCPP_LIBRARIES}
    ${CMAKE_THREAD_LIBS_INIT}
    ${Boost_LIBRARIES}
    ${DBUS_LIBRARIES}
    ${GMOCK_LIBRARIES}
    ${GTEST_BOTH_LIBRARIES}  
    ${PROCESS_CPP_LIBRARIES}
       adk-ipc
#    ${GTEST_LIBRARIES}
  )

  enable_testing()

  add_test(NAME ${PROJECT_NAME}
           COMMAND ${PROJECT_NAME})

else(GTEST_FOUND)
    message ("GTEST Not found; not building unit tests")
endif(GTEST_FOUND)
