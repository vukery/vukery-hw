# Host tests for the rollover switch's detection logic: `make -C firmware/prox/test`
SAN ?= undefined
CFLAGS ?= -std=c11 -D_DEFAULT_SOURCE -Wall -Wextra -Werror -O1 -g -fsanitize=$(SAN) -fno-sanitize-recover=all
SRC = test_sense.c ../prox_sense.c

test: build/test_sense
	./build/test_sense

build/test_sense: $(SRC) ../prox_sense.h Makefile
	mkdir -p build
	$(CC) $(CFLAGS) -I.. $(SRC) -lm -o $@

clean:
	rm -rf build

.PHONY: test clean
