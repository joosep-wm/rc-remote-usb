all: cad harness firmware

cad:
	uv run cad/remote.py

harness:
	mkdir -p build/electrical
	uv run wireviz electrical/harness.yml -o build/electrical

cart:
	uv run components/digikey_cart.py

firmware:
	cd firmware && cargo build --release

.PHONY: all cad harness cart firmware
