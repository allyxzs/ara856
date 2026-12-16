.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src tests

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara856 demo

grafico:
	./bin/ara856 grafico assets/grafico.svg

serve:
	./bin/ara856 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara856 demo
	./bin/ara856 projetar exemplo/flash.json
	./bin/ara856 grafico .grafico-check.svg
	diff assets/grafico.svg .grafico-check.svg; rc=$$?; rm -f .grafico-check.svg; exit $$rc

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -f .grafico-check.svg
