import streamlit as st
import anthropic
import pandas as pd

# ==========================================
# 1. PAGE CONFIGURATION & UI SETUP
# ==========================================
st.set_page_config(page_title="AutoPRD Engine", page_icon="🧠", layout="wide")

st.title("🧠 Automated Product Insights & PRD Engine")
st.markdown("""
Welcome to the AI-Powered Product Workflow Assistant! 
Upload your raw product metrics or describe a user friction point, and this tool will automatically generate a Root Cause Analysis (RCA) and a draft Product Requirements Document (PRD).
""")

# ==========================================
# 2. SIDEBAR: API KEY MANAGEMENT
# ==========================================
# Best practice: Don't hardcode API keys. Let the user input it in the sidebar.
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Enter your Anthropic API Key:", type="password")
    st.markdown("[Get your API key here](https://console.anthropic.com/)")
    
    st.divider()
    st.subheader("About this tool")
    st.write("Built by Nitin to bridge the gap between data analytics and product execution.")

# ==========================================
# 3. MAIN UI: DATA INPUT
# ==========================================
st.subheader("Step 1: Input Product Data")
input_method = st.radio("How would you like to provide the data?", ["Text Description", "Upload CSV File"])

raw_data = ""

if input_method == "Text Description":
    raw_data = st.text_area(
        "Describe the funnel drop-off or user friction point:", 
        height=150,
        placeholder="Example: We noticed a 22% drop-off in the checkout funnel right after users are asked to input their shipping address on mobile devices. Our average session duration also dropped by 15 seconds..."
    )
else:
    uploaded_file = st.file_uploader("Upload your raw product metrics (CSV)", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.dataframe(df.head()) # Show a preview of the data
        # Convert dataframe to string so Claude can read it
        raw_data = df.to_string() 

# ==========================================
# 4. PROMPT ENGINEERING PIPELINE
# ==========================================
# This is the core "AI Product" skill you are demonstrating.
def generate_rca_and_prd(data, key):
    # Initialize the Anthropic clientstreamlit run app.py
    client = anthropic.Anthropic(api_key=key)
    
    # System prompt: Tells Claude HOW to act.
    system_prompt = """You are an elite Senior AI Product Manager. 
    Your goal is to analyze raw product metrics, identify the root cause of user friction, and write a structured PRD to solve it.
    Be concise, data-driven, and focus on actionable engineering steps."""

    # User prompt: The actual task + the user's data.
    user_prompt = f"""
    Here is the raw product data / friction report:
    <data>
    {data}
    </data>

    Please output a report with two distinct sections:

    ### Part 1: Root Cause Analysis (RCA)
    - What is happening?
    - Why is it happening? (Hypothesis)
    - Business Impact

    ### Part 2: Product Requirements Document (PRD)
    - Problem Statement
    - Proposed Solution
    - Key Features (User Stories)
    - Success Metrics (KPIs)
    """

    # Call the Claude API
    with st.spinner("🧠 Claude is analyzing the data and writing the PRD..."):
        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                temperature=0.4, # Low temperature for more analytical/factual responses
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            return response.content[0].text
        except Exception as e:
            return f"❌ An error occurred: {e}"

# ==========================================
# 5. EXECUTION & OUTPUT
# ==========================================
st.subheader("Step 2: Generate Insights")

if st.button("Generate RCA & PRD", type="primary"):
    if not api_key:
        st.warning("⚠️ Please enter your Anthropic API Key in the sidebar first.")
    elif not raw_data:
        st.warning("⚠️ Please provide some data or text to analyze.")
    else:
        # Run the function and display the output
        result = generate_rca_and_prd(raw_data, api_key)
        
        st.divider()
        st.subheader("📊 Output")
        
        # Display the result in a nice markdown box
        st.markdown(result)