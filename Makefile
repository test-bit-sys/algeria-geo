.PHONY: build check export-excel demo test test-python test-node clean

build:
	python scripts/build.py

check:
	python scripts/build.py --check --strict

export-excel:
	python scripts/export_excel.py

demo: build
	cd packages/node && npm run build
	mkdir -p docs/lib && cp packages/node/dist/esm/*.js docs/lib/
	python -m http.server 8000 --directory docs

test-python:
	cd packages/python && pytest -v

test-node:
	cd packages/node && npm run build && npm run typecheck && npm test && npm run size

test: build test-python test-node

clean:
	rm -rf dist _site docs/lib packages/node/dist packages/node/src/data.ts packages/node/src/map-data.ts packages/python/src/algeria_geo/data
