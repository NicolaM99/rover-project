install:
	python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt

run:
	source venv/bin/activate && python web_interface/app.py

test:
	source venv/bin/activate && pytest tests/

lint:
	source venv/bin/activate && flake8 src/

format:
	source venv/bin/activate && black src/

docs:
	sphinx-build -b html docs/ docs/_build/ 