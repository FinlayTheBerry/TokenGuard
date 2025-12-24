CC = ./musl/bin/gcc
CFLAGS = -static -Wall -Wextra -Werror -Wpedantic

DEBUG ?= no
ifeq ($(DEBUG),yes)
    CFLAGS += -g -O0
endif

tokenguard: tokenguard.c | musl
	$(CC) $(CFLAGS) -o ./tokenguard ./tokenguard.c

install:
	@sudo /bin/sh -c 'cp ./tokenguard /usr/bin/tokenguard && chown +0:+0 /usr/bin/tokenguard && chmod 6755 /usr/bin/tokenguard'
	@echo Installed setuid binary to /usr/bin/tokenguard

musl:
	@echo Downloading Musl...
	@curl https://musl.cc/x86_64-linux-musl-native.tgz -o ./musl.tgz --progress-bar
	@tar -xvf ./musl.tgz 1>/dev/null 2>&1
	@rm ./musl.tgz
	@mv ./x86_64-linux-musl-native ./musl
	@echo Installed Musl to ./musl