import pandas as pd
from sklearn.tree import DecisionTreeRegressor, plot_tree
import matplotlib.pyplot as plt
import pickle
import os

# Create visualisations directory
os.makedirs('visualisations', exist_ok=True)

def visualize_model(model_path, cols_path, output_name, title):
    print(f"Visualizing {title}...")
    
    # Load model and columns
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(cols_path, 'rb') as f:
        feature_names = pickle.load(f)
        
    # Create plot
    plt.figure(figsize=(25, 15))
    plot_tree(model, 
              feature_names=feature_names,
              filled=True, 
              rounded=True, 
              fontsize=10,
              max_depth=5) # Increased depth for more detail
    
    plt.title(f"Decision Tree Visualization: {title} (Partial view)", fontsize=20)
    plt.savefig(f'visualisations/{output_name}.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved to visualisations/{output_name}.png")

# Visualize Model 1
visualize_model(
    'models/idea_model.pkl', 
    'models/model1_cols.pkl', 
    'idea_tree', 
    'Innovation Idea Scorer'
)

# Visualize Model 2
visualize_model(
    'models/folder_model.pkl', 
    'models/model2_cols.pkl', 
    'folder_tree', 
    'Project Folder Scorer'
)

print("\nVisualization complete! Check the 'visualisations/' folder.")
