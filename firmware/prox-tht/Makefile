# Proximity rollover switch firmware, through-hole board (AVR32DA28). MIT.
#   make                       build prox.hex (needs avr-gcc with AVR DA support: see README.md)
#   make flash PORT=/dev/...   program a board over UPDI with a USB-serial adapter (avrdude)
#   make live PORT=/dev/...    show its live readings
#   make test                  the detection tests, on this computer (shared with ../prox)
MCU    ?= avr32da28
PORT   ?=
CC     := avr-gcc
SENSE  := ../prox
CFLAGS := -mmcu=$(MCU) -Os -std=gnu11 -Wall -Wextra -I$(SENSE) \
          -ffunction-sections -fdata-sections
SRC    := prox.c $(SENSE)/prox_sense.c

all: prox.hex

prox.elf: $(SRC) $(SENSE)/prox_sense.h Makefile
	$(CC) $(CFLAGS) $(SRC) -Wl,--gc-sections -o $@
	avr-size $@

prox.hex: prox.elf
	avr-objcopy -O ihex -R .eeprom $< $@

flash: prox.hex
	@test -n "$(PORT)" || { echo "give the adapter's port: make flash PORT=/dev/cu.usbserial-..."; false; }
	avrdude -c serialupdi -p $(MCU) -P $(PORT) -b 115200 -U flash:w:prox.hex:i

live:
	@test -n "$(PORT)" || { echo "give the adapter's port: make live PORT=/dev/cu.usbserial-..."; false; }
	python3 ../../tools/prox_flash.py --live --port $(PORT)

test:
	$(MAKE) -C $(SENSE)/test

clean:
	rm -f prox.elf prox.hex

.PHONY: all flash live test clean
