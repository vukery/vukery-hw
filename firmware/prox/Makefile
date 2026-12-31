# Proximity rollover switch firmware (CH32X035G8U6).
#   make deps     fetch ch32fun (MIT) at the version this was written against, into ./ch32fun
#   make          build prox.bin (needs a RISC-V GCC: see README.md)
#   make test     the detection tests, on this computer (no RISC-V GCC needed)
#   make tool     build minichlink, ch32fun's flashing program (needs libusb: see README.md)
#   make flash    flash a board through a WCH-LinkE (tools/prox_flash.py, which runs minichlink)
CH32FUN_REPO := https://github.com/cnlohr/ch32fun.git
CH32FUN_REV  := b199fa5163743c5fdc7105207fcb2e3ec694a434
CH32FUN_DIR  ?= $(CURDIR)/ch32fun

TARGET             := prox
TARGET_MCU         := CH32X035
TARGET_MCU_PACKAGE := CH32X035G8U6
ADDITIONAL_C_FILES := prox_sense.c
EXTRA_CFLAGS       := -Wextra -Wno-unused-parameter
CH32FUN            := $(CH32FUN_DIR)/ch32fun

all: build

# The xPack RISC-V GCC keeps its C library headers next to the compiler: find them.
XPACK_GCC := $(shell command -v riscv-none-elf-gcc 2>/dev/null)
ifneq ($(XPACK_GCC),)
PREFIX ?= riscv-none-elf
NEWLIB ?= $(abspath $(dir $(XPACK_GCC))/../riscv-none-elf/include)
endif

ifneq ($(wildcard $(CH32FUN)/ch32fun.mk),)
include $(CH32FUN)/ch32fun.mk
else
build:
	@echo "ch32fun is not here yet: run 'make deps' first" && false
endif

deps:
	@if [ ! -d "$(CH32FUN_DIR)/.git" ]; then git clone --filter=blob:none $(CH32FUN_REPO) "$(CH32FUN_DIR)"; fi
	git -C "$(CH32FUN_DIR)" fetch --quiet origin $(CH32FUN_REV) || true
	git -C "$(CH32FUN_DIR)" checkout --quiet $(CH32FUN_REV)
	@echo "ch32fun at $(CH32FUN_REV)"

test:
	$(MAKE) -C test

tool:
	$(MAKE) -C "$(CH32FUN_DIR)/minichlink"

flash: build
	python3 ../../tools/prox_flash.py $(TARGET).bin

clean:
	rm -f $(TARGET).elf $(TARGET).bin $(TARGET)_ext.bin $(TARGET).hex $(TARGET).lst $(TARGET).map
	$(MAKE) -C test clean

.PHONY: all deps test tool flash clean
