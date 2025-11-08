import pandas as pd

def save_to_csv(data, file_path="output.csv"):
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False)
    return f"✅ Data saved to {file_path}"