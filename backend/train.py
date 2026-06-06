import pandas as pd
from sklearn.tree import DecisionTreeRegressor
import pickle
import os

os.makedirs('models', exist_ok=True)

# Train Model 1 (Idea)
print("Training Text Idea Model...")
df1 = pd.read_csv('data/text_ideas_dataset.csv')
df1 = pd.get_dummies(df1, columns=['idea_domain'])
X1 = df1.drop('innovation_score', axis=1)
y1 = df1['innovation_score']
dt1 = DecisionTreeRegressor(max_depth=6, random_state=42)
dt1.fit(X1, y1)

# Save column names for inference
with open('models/model1_cols.pkl', 'wb') as f:
    pickle.dump(X1.columns.tolist(), f)

with open('models/idea_model.pkl', 'wb') as f:
    pickle.dump(dt1, f)

# Train Model 2 (Folder)
print("Training Folder Project Model...")
df2 = pd.read_csv('data/project_files_dataset.csv')
X2 = df2.drop('innovation_score', axis=1)
y2 = df2['innovation_score']
dt2 = DecisionTreeRegressor(max_depth=6, random_state=42)
dt2.fit(X2, y2)

with open('models/model2_cols.pkl', 'wb') as f:
    pickle.dump(X2.columns.tolist(), f)

with open('models/folder_model.pkl', 'wb') as f:
    pickle.dump(dt2, f)

print("Decision Tree Regressor Models trained and saved successfully in 'models/' directory.")
