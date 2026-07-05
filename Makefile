.PHONY: test privacy check build

test:
	python -m unittest discover -s tests -v

privacy:
	job-agent privacy-check .

check: test privacy

build:
	python -m pip wheel . --no-deps -w dist

