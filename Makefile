# Ḥanzalā — growth & deen plan
#   make build   — regenerate docs/ from the sources (md + json)
#   make check   — build + run the audit checks (what CI runs)
#   make serve   — serve the built site locally at http://localhost:8000

.PHONY: build check serve

build:
	python3 build_docs.py

check:
	python3 check_site.py

serve:
	python3 -m http.server 8000 --directory docs
