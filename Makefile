.DEFAULT_GOAL := none

SOURCES := $(shell find diagrammes -type f -name "*.puml")
PNGS := $(SOURCES:diagrammes/%.puml=build/diagrammes/%.png)

install:
	pip install -r requirements.txt

png:
	@echo "Building diagrams using Python PlantUML client..."
	python3 scripts/build_diagrams.py

clean:
	rm -rf build/diagrammes

.PHONY: png clean
