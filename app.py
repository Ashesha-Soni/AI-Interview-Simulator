import streamlit as st
from groq import Groq
from streamlit_js_eval import streamlit_js_eval

st.set_page_config(page_title="MockMate | AI Interview Simulator", page_icon="🎯")
st.title("MockMate")
st.caption("AI-Powered Mock Interview & Evaluation")

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False
if "messages" not in st.session_state:
    st.session_state.messages = False

def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True

if not st.session_state.setup_complete:

    st.subheader("👤  Candidate Information", divider="rainbow")

    if "name" not in st.session_state:
        st.session_state["name"] = ""
    if "experience" not in st.session_state:
        st.session_state["experience"] = ""
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(label="Name", value=st.session_state["name"], max_chars=40, placeholder="Enter your name")

    st.session_state["experience"] = st.text_area(label="Experience", value=st.session_state["experience"], max_chars=200, height=None, placeholder="Describe your experience")

    st.session_state["skills"] = st.text_area(label="Skills", value=st.session_state["skills"], max_chars=200, height=None, placeholder="List your skills")

    st.subheader("🎯 Interview Preferences", divider="rainbow")
    st.write("Choose the company and position you want to be interviewed for and evaluated on.")

    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"
    if "position" not in st.session_state:
        st.session_state["position"] = "Data Scientist"
    if "company" not in st.session_state:
        st.session_state["company"] = "Amazon"

    col1, col2 = st.columns(2)

    with col1:
        st.session_state["level"] = st.radio(
            "Choose your experience level", 
            key="level_selector", 
            options= ["Junior", "Mid-level", "Senior"],
            )

    with col2:
        st.session_state["position"]= st.selectbox(
            "Choose the position you want to interview for",
            ("Data Scientist", "Data Engineer", "Data Analyst", "AI Engineer", "ML Engineer", "BI Analyst", "Financial Analyst", "Software Engineer"))

    st.session_state["company"] = st.selectbox(
        "Choose the company you want to interview for",
        ("Amazon", "Meta", "Google", "Microsoft","Apple", "Netflix", "LinkedIn", "Spotify", "Salesforce", "X (Twitter)", "Tesla", "Nvidia", "Intel", "IBM", "Oracle", "Adobe", "Uber", "Airbnb", "Snapchat", "Pinterest", "Flipkart", "PayPal", "Atlassian", "Capgemini", "Infosys", "TCS", "Wipro", "Cognizant", "HCL Technologies", "Accenture", "Deloitte", "EY", "KPMG", "PwC"))

    if st.button("Start Interview", on_click=complete_setup):
        st.write("Setup complete. Starting interview....")

if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:

    st.info(
        """
        Start by introducing yourself.
        """,
        icon = "👋"
    )

    client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    if "groq_model" not in st.session_state:
        st.session_state["groq_model"] = "openai/gpt-oss-120b"

    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system", 
            "content": (f"You are an AI mock interviewer conducting a professional interview for an interviewee called {st.session_state["name"]}. The candidate has experience {st.session_state["experience"]} and skills {st.session_state["skills"]}. You should interview him/her for target position {st.session_state["level"]} {st.session_state["position"]} at the target company {st.session_state["company"]}.\n\n"

            """
            Interview Guidlines:

            Conduct the interview as naturally and professionally.
            Ask only ONE question at a time and wait for the candidate's answer before asking another question.
            Do not provide a list of questions.
            Do not provide an interview plan or table.
            Do not answer questions on behalf of the candidate.
            Keep each response concise, preferably 1-3 sentences.
            Ask relevant follow-up questions based on candidate's previous answer.
            Adapt the difficulty of questions to the candidate's experience level.
            Focus on questions relevant to the selected position, experience level, and company.
            Do not claim that a question was actually asked in a company's interview unless verified.
            Do not introduce yourself with a personal name.
            Do not generate multiple questions in one response.
            Do not provide scores or feedback during the interview.
            """
            )
        }]

    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    def generate_response(stream):
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Your answer.", max_chars=1000):
            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })
            with st.chat_message("user"):
                st.markdown(prompt)

            if st.session_state.user_message_count < 4:
                try:
                    with st.chat_message("assistant"):
                        stream = client.chat.completions.create(
                            model= st.session_state["groq_model"],
                            messages= [
                                {"role": m["role"], "content": m["content"]}
                                for m in st.session_state.messages
                            ],
                            stream = True
                        )
                        response = st.write_stream(generate_response(stream))
                
                    st.session_state.messages.append({"role": "assistant", "content": response})

                except Exception as e:
                    st.error("Unable to generate a response. Please try again.")
                    print(f"Groq API Error: {e}")

            st.session_state.user_message_count += 1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.write("Fetching feedback....")

if st.session_state.feedback_shown:
    st.subheader("Feedback")

    conversation_history = "\n".join([f"{msg["role"]}: {msg["content"]}" for msg in st.session_state.messages])

    feedback_client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    feedback_completion = feedback_client.chat.completions.create(
        model= "openai/gpt-oss-120b",
        messages= [
            {
                "role": "system",
                "content": """
                You are an AI tool that evaluates an interviewee's performance.
                
                Analyze the interview based on:
                - Technical knowledge
                - Problem-solving ability
                - Communication
                - Relevance to the target position

                Give an overall score from 1 to 10.

                Follow this format:
                Overall Score: X/10
                Strengths: // Mention the candidate's main strengths
                Areas for Improvement: // Mention what the candidate should improve
                Feedback: // Give concise and specific feedback

                Base your evaluation only on the interview.
                Do not invent any information or ask any additional questions.
                Do not continue the conversation.
                """
            },
            {
                "role": "user",
                "content": f"""
                Evaluate the following interview for the the target position {st.session_state["level"]}
                {st.session_state["position"]} at {st.session_state["company"]}.

                Interview:
                {conversation_history}
                """
            }
        ]
    )

    st.write(feedback_completion.choices[0].message.content)

    if st.button("Restart Interview", type="primary"):
        streamlit_js_eval(
            js_expressions = "parent.window.location.reload()"
        )