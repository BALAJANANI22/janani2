import streamlit as st
import pandas as pd
import re
from duckduckgo_search import DDGS
import time # Import time for simulation

# --- Data Loading and Preparation ---
try:
    df_news = pd.read_csv('news.csv')
    trusted_urls = df_news['url'].tolist()
    # Clean up trusted URLs - remove comments and whitespace
    trusted_urls = [url.split('#')[0].strip() for url in trusted_urls if isinstance(url, str)]
    print("Trusted URLs loaded successfully.")
except FileNotFoundError:
    st.error("Error: news.csv not found. Please make sure the file is in the same directory.")
    trusted_urls = []

# --- Streamlit App Structure and Frontend Design ---
st.markdown(
    """
    <style>
    .reportview-container {
        background: linear-gradient(to right, #f63366, #ffb3ba); /* Gradient background */
        color: white; /* Default text color */
    }
    .sidebar .sidebar-content {
        background: linear-gradient(to right, #f63366, #ffb3ba); /* Gradient background for sidebar */
    }
    h1 {
        color: white; /* Title color */
        text-align: center;
        animation: fadeIn 2s ease-in-out; /* Simple fade-in animation */
    }
    @keyframes fadeIn {
        0% { opacity: 0; }
        100% { opacity is 1; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title('Fake News Detector')
st.write('Enter a news article below to check its credibility by verifying the URLs against trusted sources.')

# --- User Input ---
article_text = st.text_area("Paste the news article here:")

# --- URL Extraction ---
url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
extracted_urls = re.findall(url_pattern, article_text)

# --- DuckDuckGo Search and Cross-checking ---
def check_url_with_trusted_sources(url, trusted_urls):
    """Searches DuckDuckGo for a URL and checks if any result matches trusted sources."""
    if not trusted_urls:
        return False # Cannot cross-check if no trusted URLs are loaded

    with DDGS() as ddgs:
        try:
            results = [r['link'] for r in ddgs.text(url, max_results=5)]
            for result_url in results:
                # Improved check for domain matching
                try:
                    result_domain = re.findall(r'https?://(?:www\.)?([^/]+)', result_url)[0]
                    if any(re.findall(r'https?://(?:www\.)?([^/]+)', trusted_url)[0] in result_domain for trusted_url in trusted_urls):
                         return True
                except IndexError:
                    continue # Skip if domain extraction fails
        except Exception as e:
            st.warning(f"Could not search for {url} due to an error: {e}")
            return False
    return False

cross_check_results = {}
if extracted_urls:
    st.write("Checking URLs...")
    progress_bar = st.progress(0)
    total_urls = len(extracted_urls)
    for i, url in enumerate(extracted_urls):
        # Simulate progress
        time.sleep(0.1)
        progress_bar.progress((i + 1) / total_urls)
        cross_check_results[url] = check_url_with_trusted_sources(url, trusted_urls)
    progress_bar.empty() # Clear the progress bar when done
else:
    if article_text: # Only show this message if there was text input
        st.info("No URLs extracted from the article.")


# --- Verification Logic ---
is_likely_real = any(cross_check_results.values())

# --- Display Results and Refinement ---
if cross_check_results:
    st.write("Cross-checking results:")
    for url, found in cross_check_results.items():
        if found:
            st.success(f"- {url}: Found in trusted sources")
        else:
            st.warning(f"- {url}: Not found in trusted sources")
else:
     if extracted_urls: # Only show this if there were URLs to check but no results
         st.write("No cross-checking results available.")

# Placeholder for confidence score
st.write("Confidence Score: N/A (URL verification only)")

# User feedback section
st.write("Provide Feedback:")
feedback = st.text_area("Tell us what you think about the result:")
if st.button("Submit Feedback"):
    st.write("Thank you for your feedback!") # In a real app, you would store this feedback
