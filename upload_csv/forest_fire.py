import pickle
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")

_BASE = Path(__file__).resolve().parent
_CSV_PATH = _BASE / "Forest_fire.csv"
_MODEL_PATH = _BASE / "model.pkl"

data = pd.read_csv(_CSV_PATH)
arr = np.array(data)

X = arr[1:, 1:-1]
y_raw = arr[1:, -1]
# Labels may be 0/1 or decimals in some copies; binarize for training.
y_num = pd.to_numeric(pd.Series(y_raw.ravel()), errors="coerce").fillna(0).to_numpy()
y = (y_num >= 0.5).astype(int)
X = (
    pd.to_numeric(pd.Series(X.ravel()), errors="coerce")
    .fillna(0)
    .to_numpy()
    .reshape(X.shape)
)
X = np.rint(X).astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=0
)
log_reg = LogisticRegression(max_iter=1000)
log_reg.fit(X_train, y_train)

demo = np.array([[45, 32, 60]])
print(log_reg.predict_proba(demo))

with open(_MODEL_PATH, "wb") as f:
    pickle.dump(log_reg, f)
