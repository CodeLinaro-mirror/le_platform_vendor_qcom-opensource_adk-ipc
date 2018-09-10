 QSAP IPC Library
===============

`
Requirements
------------

* Git
* CMake
* A C++ compiler, e.g., GCC, 

How to build
-----------
apt-get install libdbus-glib-1-dev

```
mkdir build
cd build
cmake ../
make
```

The QSAP IPC library comes with some example modules that are not built by default.
To build the modules set the WITH_IPC_EXAMPLES flag on, i.e.:

```
cmake .. -DWITH_IPC_EXAMPLES=ON
```
