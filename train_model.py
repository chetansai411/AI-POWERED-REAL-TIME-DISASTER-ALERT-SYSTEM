import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score
import joblib
import os

print("Starting model training process...")

# --- 1. Load the Dataset ---
# We read our custom-made dataset into a pandas DataFrame.
try:
    data = pd.read_csv('earthquake_data.csv')
    print("Dataset 'earthquake_data.csv' loaded successfully.")
except FileNotFoundError:
    print("Error: 'earthquake_data.csv' not found. Make sure the file is in the same directory.")
    exit()

# --- 2. Prepare the Data ---
# We define our features (the inputs) and the target (the output we want to predict).
features = ['magnitude', 'depth']
target = 'severity'

X = data[features]
y = data[target]

print(f"Features (X): {features}")
print(f"Target (y): '{target}'")

# --- 3. Split Data into Training and Testing Sets ---
# This is a standard practice in machine learning. We train the model on 80% of the data
# and then test its performance on the remaining 20% that it has never seen before.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("Data split into 80% training and 20% testing sets.")

# --- 4. Choose and Train the Model ---
# We are using a Decision Tree Classifier. It's a great model for this kind of problem
# because it's easy to understand and works well with small datasets.
print("Training the Decision Tree Classifier model...")
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)
print("Model training complete.")

# --- 5. Evaluate the Model ---
# We use the test data to see how well our model performs.
print("Evaluating model performance...")
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy on test data: {accuracy * 100:.2f}%")

# --- 6. Save the Trained Model ---
# We use joblib to save our trained model to a file. This process is called serialization.
# Our main application will load this file to make predictions.
model_directory = 'model'
if not os.path.exists(model_directory):
    os.makedirs(model_directory)

model_filename = os.path.join(model_directory, 'severity_model.pkl')
joblib.dump(model, model_filename)

print(f"\nModel successfully trained and saved to '{model_filename}'")
print("You can now use this model in the main application.")