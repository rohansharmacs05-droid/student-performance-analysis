
import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# 1. Load student dataset
df = pd.read_csv(
    "student/student-mat.csv",
    sep=None,
    engine="python"
)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)
print("Dataset columns:", df.columns.tolist())

# 2. Select input features
features = [
    "G1",
    "G2",
    "studytime",
    "absences",
    "failures"
]

X = df[features]

# 3. Select target column
y = df["G3"]

# 4. Split dataset into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# 5. Create machine learning algorithms
models = {
    "Linear Regression": LinearRegression(),

    "Decision Tree": DecisionTreeRegressor(
        random_state=42
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )
}

best_model = None
best_mae = float("inf")
best_name = ""

# 6. Train and evaluate all models
for name, model in models.items():

    print("\nTraining:", name)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, predictions
    )

    rmse = mean_squared_error(
        y_test, predictions
    ) ** 0.5

    r2 = r2_score(y_test, predictions)

    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("R2 Score:", round(r2, 2))

    if mae < best_mae:
        best_mae = mae
        best_model = model
        best_name = name

# 7. Save the best model
os.makedirs("model", exist_ok=True)

joblib.dump(
    {
        "model": best_model,
        "features": features,
        "model_name": best_name
    },
    "model/student_model.pkl"
)

print("\nBest Model:", best_name)
print("Best MAE:", round(best_mae, 2))
print("Model saved successfully!")
