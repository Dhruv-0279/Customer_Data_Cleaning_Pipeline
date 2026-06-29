import streamlit as st
import pandas as pd
import re
import emoji
import nltk
import contractions
from nltk.corpus import stopwords

# --- CONFIGURATION ---
# Check for NLTK data; download if missing (common deployment issue)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Define stopwords but PROTECT negation words. 
# Removing 'not' breaks sentiment analysis (e.g., "not good" becomes "good").
base_stopwords = set(stopwords.words('english'))
negation_words = {
    'not', 'no', 'nor', 'don', "don't", 'ain', 'aren', "aren't", 
    'couldn', "couldn't", 'didn', "didn't", 'doesn', "doesn't", 
    'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 
    'isn', "isn't", 'mightn', "mightn't", 'mustn', "mustn't", 
    'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 
    'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 
    'wouldn', "wouldn't"
}
FINAL_STOPWORDS = base_stopwords - negation_words

# TODO: Add a custom slang dictionary for NewtonAI specific terms later
# CUSTOM_SLANG = {'cx': 'customer', 'ux': 'user experience'}

# --- CLEANING FUNCTIONS ---

def clean_noise(text):
    """Handles basic cleanup: HTML stripping and emoji removal."""
    if not text: return ""
    
    # Strip HTML (sometimes users paste formatted text)
    text = re.sub(r'<.*?>', '', text)
    # Nuke emojis - they break the tokenizer usually
    text = emoji.replace_emoji(text, replace='')
    return text

def normalize_text(text):
    """
    Standardizes text format.
    1. Fix contractions (can't -> cannot)
    2. Reduce elongated chars (soooo -> so)
    """
    # Fix contractions first so we don't mess up grammar
    text = contractions.fix(text)
    
    # regex pattern: find char repeated >2 times, reduce to 2
    # e.g., "goooood" -> "good"
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    
    return text

def tokenize_and_filter(text):
    """Final pass: Lowercase, remove junk chars, filter stopwords."""
    text = text.lower()
    # Keep only letters and spaces
    text = re.sub(r'[^a-z\s]', '', text)
    
    words = text.split()
    # vital: check against our modified stopword list
    filtered_words = [w for w in words if w not in FINAL_STOPWORDS]
    
    return " ".join(filtered_words)

def run_pipeline(raw_input):
    """
    Wrapper to run the full cleaning process.
    Returns tuple: (cleaned_string, success_bool)
    """
    if not isinstance(raw_input, str):
        return "", False # Handle NaNs or float inputs gracefully
    
    try:
        # Step 1: Remove noise
        clean_v1 = clean_noise(raw_input)
        # Step 2: Normalize
        clean_v2 = normalize_text(clean_v1)
        # Step 3: Tokenize
        final_output = tokenize_and_filter(clean_v2)
        
        return final_output, True
    except Exception as e:
        # Log this in production, for now just print to console
        print(f"Failed to clean input: {raw_input} | Error: {e}")
        return raw_input, False

# --- STREAMLIT APP ---

# Cache data loading so the app doesn't freeze on every interaction
@st.cache_data
def convert_df(df):
    return df.to_csv(index=False).encode('utf-8')

def main():
    st.set_page_config(page_title="NewtonAI Cleaner", layout="wide")
    
    st.title("NewtonAI: Customer Data Cleaning Pipeline")
    st.markdown("**Created by:** Dhruv Oswal (Data Eng. Intern)")
    
    with st.sidebar:
        st.header("Instructions")
        st.info("Upload your raw customer feedback (Excel/CSV). Ensure there is a column named 'Comment'.")

    uploaded_file = st.file_uploader("Upload Dataset", type=["xlsx", "csv"])

    if uploaded_file:
        # Load logic
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
        except Exception as e:
            st.error(f"Could not read file. Is it corrupted? Error: {e}")
            return

        st.write(f"Loaded {len(df)} rows successfully.")

        if 'Comment' not in df.columns:
            st.error("Missing required column: 'Comment'")
            st.warning(f"Found columns: {list(df.columns)}")
            return

        if st.button("Start Cleaning Process"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # 1. Calc stats before
            df['Word_Count_Before'] = df['Comment'].astype(str).apply(lambda x: len(x.split()))
            
            status_text.text("Running pipeline...")
            progress_bar.progress(30)
            
            # 2. Apply the pipeline
            # Using zip allows us to get both the result and the status flag in one go
            results = df['Comment'].apply(run_pipeline)
            df['Cleaned_Comment'] = [res[0] for res in results]
            df['Is_Valid'] = [res[1] for res in results]
            
            progress_bar.progress(80)
            
            # 3. Calc stats after
            df['Word_Count_After'] = df['Cleaned_Comment'].apply(lambda x: len(str(x).split()))
            
            progress_bar.progress(100)
            status_text.text("Done!")
            
            # Results Display
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Success Rate", f"{df['Is_Valid'].mean():.1%}")
            with col2:
                avg_reduction = 100 - (df['Word_Count_After'].sum() / df['Word_Count_Before'].sum() * 100)
                st.metric("Noise Reduction", f"{avg_reduction:.1f}%")

            st.subheader("Data Preview (First 5 Rows)")
            st.dataframe(df[['Comment', 'Cleaned_Comment']].head())

            # Download
            csv_data = convert_df(df)
            st.download_button(
                label="Download Cleaned Data",
                data=csv_data,
                file_name='newtonai_cleaned_comments.csv',
                mime='text/csv',
            )

if __name__ == "__main__":
    main()