KERNEL ?= ../src
run: test
	./test
test: test.c $(KERNEL)/drivers/input/touchscreen/goodix/goodix_ts_filter.h
	$(CC) -Wall -Wno-unused -I$(KERNEL)/drivers/input/touchscreen/goodix -o $@ test.c
clean:
	rm -f test
.PHONY: run clean
