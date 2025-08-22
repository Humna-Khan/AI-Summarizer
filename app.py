import streamlit as st
import pickle
import os
import fitz  #PyMuPDF
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import ollama
import time


class GenericWebsite:
    def __init__(self, url):
        self.url = url

    def scrape(self):
        """Scrapes all visible text from the webpage using Selenium"""
        chrome_options = Options()
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")

        driver = webdriver.Chrome(options=chrome_options)
        driver.get(self.url)
        time.sleep(3)  

        elements = driver.find_elements(By.XPATH, "//body//*[not(self::script) and not(self::style)]")
        text = "\n".join([el.text for el in elements if el.text.strip() != ""])
        driver.quit()
        return text


def extract_text_from_pdf(uploaded_file):
    """Extracts all text from a PDF file"""
    text = ""
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    for page in doc:
        text += page.get_text("text")
    return text


def summarize_text(text, model="llama3"):
    """Summarizes text using Ollama"""
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": f"Summarize this:\n\n{text}"}]
    )
    return response['message']['content']


def save_summary(summary, filename="summary.pkl"):
    """Saves summary to pickle file"""
    with open(filename, "wb") as f:
        pickle.dump(summary, f)


def load_summary(filename="summary.pkl"):
    """Loads summary from pickle file"""
    if os.path.exists(filename):
        with open(filename, "rb") as f:
            return pickle.load(f)
    return None

#Streamlit UI

st.set_page_config(page_title="AI Summarizer", page_icon="📝", layout="wide")

st.title("📝 AI Summarizer")
st.write("Upload a PDF or enter a website URL to generate an AI-powered summary.")

option = st.radio("Choose input type:", ["📄 PDF", "🌐 Website"], horizontal=True)

if option == "📄 PDF":
    uploaded_file = st.file_uploader("Upload a PDF file", type=["pdf"])
    if uploaded_file:
        with st.spinner("Extracting text from PDF..."):
            text = extract_text_from_pdf(uploaded_file)
        if text:
            if st.button("Summarize PDF"):
                with st.spinner("Summarizing... Please wait ⏳"):
                    summary = summarize_text(text)
                    save_summary(summary, "summary.pkl")
                    st.success("✅ Summary generated!")
                    st.subheader("Summary:")
                    st.write(summary)

elif option == "🌐 Website":
    url = st.text_input("Enter Website URL")
    if url:
        if st.button("Scrape & Summarize"):
            with st.spinner("Scraping website..."):
                scraper = GenericWebsite(url)
                text = scraper.scrape()
            if text:
                with st.spinner("Summarizing... Please wait ⏳"):
                    summary = summarize_text(text)
                    save_summary(summary, "summary.pkl")
                    st.success("✅ Summary generated!")
                    st.subheader("Summary:")
                    st.write(summary)

#Load Previously Saved Summary
st.sidebar.header("📂 Saved Summary")
if st.sidebar.button("Load Last Summary"):
    last_summary = load_summary("summary.pkl")
    if last_summary:
        st.sidebar.success("Loaded last summary")
        st.sidebar.write(last_summary)
    else:
        st.sidebar.warning("No saved summary found.")

