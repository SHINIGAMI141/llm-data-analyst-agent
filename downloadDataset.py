# import kagglehub

# # Download latest version
# path = kagglehub.dataset_download("umuttuygurr/e-commerce-customer-behavior-and-sales-analysis-tr",path="./dataset")

# print("Path to dataset files:", path)

import kagglehub
import os
import shutil

# download
download_path = kagglehub.dataset_download("umuttuygurr/e-commerce-customer-behavior-and-sales-analysis-tr")

# target folder in current working directory
target_dir = os.path.join(os.getcwd(), "dataset")
os.makedirs(target_dir, exist_ok=True)

# move downloaded dataset into it
final_path = os.path.join(target_dir, os.path.basename(download_path))
if os.path.exists(final_path):
    shutil.rmtree(final_path)

shutil.move(download_path, final_path)

print("Saved to:", final_path)