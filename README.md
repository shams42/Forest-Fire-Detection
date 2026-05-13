# Forest Fire Detection ML Model

This project is a machine learning model for forest fire detection that predicts the probability of a forest fire occurring in a given area. The model is trained on a dataset of environmental variables such as temperature, humidity, wind speed, and other factors that contribute to the likelihood of a forest fire.

## Installation

Use Python 3.9+ (3.10+ recommended). Create a virtual environment and install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

Train (or retrain) the model from the project root so `model.pkl` matches your installed scikit-learn:

```bash
python forest_fire.py
```

## Usage — web form app (single prediction)

From the **project root** (same folder as `app.py`):

**`run_server.py` (recommended):** serves **frontend** and **backend** on different ports (default **1023** and **1024**). Your browser opens the frontend; the SPA calls the API on the other port (CORS enabled).

- **macOS:** double-click `run_server.command`, or `./venv/bin/python run_server.py`
- **Windows:** double-click `run_server.bat`
- **Linux / terminal:** `./run_server.sh` or `./venv/bin/python run_server.py`

Defaults:

- **Frontend:** http://127.0.0.1:1023/
- **API:** http://127.0.0.1:1024/api/predict  

Override with environment variables, e.g. `FRONTEND_PORT=11023 BACKEND_PORT=11024 ./venv/bin/python run_server.py` (on some systems, ports numbered below 1024 need administrator privileges).

**Single-process dev (UI + API on one port):**

```bash
python app.py
```

Then open **http://127.0.0.1:5050** (or `PORT=8080 python app.py`). The SPA uses a relative API URL on the same origin.

## Usage — batch CSV upload app

From the `upload_csv` folder:

```bash
cd upload_csv
python forest_fire.py   # optional: writes model.pkl in this folder
python app.py
```

Open **http://127.0.0.1:5051** and upload a CSV with the same column layout as `Forest_fire.csv` (first column ignored for features; last column treated as label; middle columns are features).

## Dataset

`Forest_fire.csv` in the project root (and a copy under `upload_csv/`) contains environmental variables and labels used for training.

## Model

The machine learning model is a **logistic regression** classifier. Retrain with `forest_fire.py` after upgrading scikit-learn so `model.pkl` stays compatible.

## Future Work

Possible improvements: more features, other algorithms, and deployment hardening.

## Contributors

- Vishal Raj
- Vedant Shinde

## Website Link

[Forest Fire Detection](http://vedantshinde.pythonanywhere.com/)
