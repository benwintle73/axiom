#!/bin/sh
cd "$(dirname "$0")" && out=$(mktemp) && ${CXX:-clang++} -std=c++17 -O1 -Wall -Wextra -Werror -Wno-format-extra-args -Wno-format-security pattern_test.cpp -o "$out" && "$out"; r=$?; rm -f "$out"; exit $r
