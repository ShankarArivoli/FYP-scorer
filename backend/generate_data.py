import pandas as pd
import numpy as np
import random
import os

os.makedirs('data', exist_ok=True)
os.makedirs('models', exist_ok=True)

# Dataset 1: Text Ideas
num_samples = 2000
domains = ['AI/ML', 'Web Dev', 'Mobile App', 'IoT', 'Blockchain', 'Cybersecurity', 'Cloud Computing', 'Data Science', 'Other']

data1 = []
for _ in range(num_samples):
    num_words = random.randint(10, 500)
    idea_domain = random.choice(domains)
    kw_count = random.randint(0, 25)
    
    # Calculate synthetic score
    base_score = 40
    if idea_domain in ['AI/ML', 'Blockchain', 'IoT']: base_score += 15
    base_score += min(20, num_words // 15)
    base_score += kw_count * 1.5
    
    score = min(100, max(0, int(base_score + random.randint(-10, 10))))
    data1.append({'num_words': num_words, 'idea_domain': idea_domain, 'kw_count': kw_count, 'innovation_score': score})

df1 = pd.DataFrame(data1)
df1.to_csv('data/text_ideas_dataset.csv', index=False)

# Dataset 2: Project Folders
data2 = []
for _ in range(num_samples):
    num_files = random.randint(1, 1000)
    total_loc = random.randint(100, 100000)
    num_technologies = random.randint(1, 20)
    has_readme = random.choice([0, 1])
    readme_length = random.randint(0, 5000) if has_readme else 0
    has_git = random.choice([0, 1])
    has_docker = random.choice([0, 1])
    
    base_score = 30
    base_score += min(20, num_files // 20)
    base_score += min(20, total_loc // 2000)
    base_score += num_technologies * 1.2
    if has_readme: base_score += 5 + min(10, readme_length // 200)
    if has_git: base_score += 5
    if has_docker: base_score += 8
    
    score = min(100, max(0, int(base_score + random.randint(-10, 10))))
    data2.append({'num_files': num_files, 'total_loc': total_loc, 'num_technologies': num_technologies, 'has_readme': has_readme, 'readme_length': readme_length, 'has_git': has_git, 'has_docker': has_docker, 'innovation_score': score})

df2 = pd.DataFrame(data2)
df2.to_csv('data/project_files_dataset.csv', index=False)
print("Datasets generated successfully in 'data/' directory.")
