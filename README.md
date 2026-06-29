# Customer_Data_Cleaning_Pipeline
🧹 Customer Data Cleaning Pipeline:
This project provides a robust, automated pipeline designed to transform raw, inconsistent customer data into structured, high-quality datasets suitable for business intelligence and predictive modeling.  
🛠️ Core Engineering & Methodology
Data Validation: The pipeline implements strict protocols to systematically identify and handle missing values, duplicate entries, and inconsistent data formatting.  
Normalization & Cleaning: Utilizes automated scripts to standardize critical fields—such as customer names, addresses, and contact information—ensuring uniformity across the entire dataset. 
Pipeline Architecture: Built using a modular design that facilitates the sequential processing of data extraction, cleaning, and transformation tasks.  
Quality Assurance: Integrates automated sanity checks to flag outliers or anomalous records that fail to meet predefined data quality benchmarks.
Interactive Demo: Includes a Streamlit dashboard that allows users to visualize cleaning metrics and explore the final, processed customer dataset. 
📁 Project Architecture
Plaintextcustomer-
data-pipeline/
├── data/                    # (Ignored by .gitignore)
├── src/                     # Source code (cleaning scripts, regex rules)
├── config/                  # Configuration files for data mapping
├── app.py                   # Streamlit dashboard for viewing cleaned data
├── run_pipeline.py          # Master execution script
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
🚀 Setup and Execution Instructions
1. Environment SetupIt is recommended to use a virtual environment to manage dependencies for this pipeline:
2.  Bash# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # (On Windows use: venv\Scripts\activate)

# Install requirements
pip install -r requirements.txt
2. Running the PipelineTo execute the cleaning process on your raw data files:
Bashpython run_pipeline.py
3. Launching the DashboardTo visualize the cleaning metrics and view the processed customer dataset:
Bashstreamlit run app.py
