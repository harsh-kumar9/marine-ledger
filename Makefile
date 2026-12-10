PYTHON ?= python3
.PHONY: test replay verify

test:
	$(PYTHON) -m unittest discover -s tests -v

replay:
	$(PYTHON) pilot.py replay --out results

verify: test
	@set -eu; tmp=$$(mktemp -d); trap 'rm -r "$$tmp"' EXIT; \
	$(PYTHON) pilot.py replay --out "$$tmp"; \
	for file in "$$tmp"/*; do diff -r "$$file" "results/$$(basename "$$file")"; done; \
	$(PYTHON) agents/review.py plan --packet "$$tmp/review_packet.json"; \
	$(PYTHON) experiments/pola-audit/audit.py > "$$tmp/pola-audit.json"; \
	diff experiments/pola-audit/results.json "$$tmp/pola-audit.json"
	$(PYTHON) experiments/pola-audit/followup/verify.py
	$(PYTHON) experiments/pola-audit/novelty/verify.py
	$(PYTHON) experiments/discovery-round-3/forbes/replay.py --check
	$(PYTHON) experiments/discovery-round-3/hosts/verify.py
	@set -eu; tmp=$$(mktemp); trap 'rm -f "$$tmp"' EXIT; \
	$(PYTHON) experiments/discovery-round-3/types/verify.py > "$$tmp"; \
	diff experiments/discovery-round-3/types/results.json "$$tmp"
	$(PYTHON) experiments/discovery-round-3/atlantis/verify.py
	$(PYTHON) experiments/discovery-round-4/west/verify.py --check
	$(PYTHON) experiments/discovery-round-4/aegean/analyze.py --check
	@set -eu; tmp=$$(mktemp); trap 'rm -f "$$tmp"' EXIT; \
	for study in brazil gazul; do \
	  $(PYTHON) experiments/discovery-round-4/$$study/verify.py > "$$tmp"; \
	  diff experiments/discovery-round-4/$$study/results.json "$$tmp"; \
	done; \
	$(PYTHON) experiments/discovery-round-4/west/independent_alignment.py > "$$tmp"; \
	diff experiments/discovery-round-4/west/independent-alignment.txt "$$tmp"
	$(PYTHON) experiments/discovery-round-5/bycatch/verify.py --check
	$(PYTHON) experiments/discovery-round-5/crab/audit.py --check
	@set -eu; tmp=$$(mktemp); trap 'rm -f "$$tmp"' EXIT; \
	$(PYTHON) experiments/discovery-round-5/hosts/verify.py > "$$tmp"; \
	diff experiments/discovery-round-5/hosts/results.json "$$tmp"
	$(PYTHON) experiments/discovery-round-5/field/verify.py --check
	$(PYTHON) experiments/discovery-round-6/attachment/verify.py --check
	$(PYTHON) experiments/discovery-round-6/epifauna/verify.py --check
	$(PYTHON) experiments/discovery-round-6/fish/verify.py --check
	@set -eu; tmp=$$(mktemp); trap 'rm -f "$$tmp"' EXIT; \
	$(PYTHON) experiments/discovery-round-6/teeth/verify.py > "$$tmp"; \
	diff experiments/discovery-round-6/teeth/results.json "$$tmp"
	$(PYTHON) experiments/discovery-round-7/burdwood/verify.py --check
	$(PYTHON) experiments/discovery-round-7/coral/verify.py --check
	$(PYTHON) experiments/discovery-round-7/snails/verify.py --check
	$(PYTHON) experiments/discovery-round-7/stars/hosts/verify.py --check
	$(PYTHON) experiments/discovery-round-7/stars/size/verify.py --check
	$(PYTHON) experiments/discovery-round-7/stars/verify.py --check
	$(PYTHON) experiments/discovery-round-7/stars/geography/verify.py --check
	$(PYTHON) experiments/discovery-round-8/depth/verify.py --check
