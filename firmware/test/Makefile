# Host tests for the hardware-free firmware core: `make -C firmware/test`
# `make -C firmware/test SAN=address,undefined` adds AddressSanitizer where it works.
CORE = ../components/vk_core
SAN ?= undefined
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O1 -g -fsanitize=$(SAN) -fno-sanitize-recover=all
SRC = test_core.c $(wildcard $(CORE)/src/*.c)

test: build/test_core
	./build/test_core

build/test_core: $(SRC) $(wildcard $(CORE)/include/*.h) Makefile
	mkdir -p build
	$(CC) $(CFLAGS) -I$(CORE)/include $(SRC) -o $@

clean:
	rm -rf build

.PHONY: test clean
