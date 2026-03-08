.PHONY: setup pipeline dashboard clean

VENV = venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip

setup:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "Setup complete. Virtual environment created and dependencies installed."

pipeline:
	$(PYTHON) load_data.py
	$(PYTHON) analysis.py
	@echo "Pipeline complete. Database created and all analyses generated."

dashboard:
	$(PYTHON) -m streamlit run dashboard.py

clean:
	rm -rf $(VENV)
	rm -f clinical_trial.db
	rm -f part2_data_overview.csv
	rm -f part3_boxplot.png
	rm -f part3_statistical_results.csv
	rm -f part4_results.txt
	@echo "Cleaned all generated files and virtual environment."
