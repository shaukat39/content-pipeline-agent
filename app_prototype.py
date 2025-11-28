"""
Content Pipeline Agent - PROTOTYPE VERSION
Simplified version for testing core functionality
Run with: streamlit run app_prototype.py
"""
import streamlit as st
import time
from datetime import datetime

# Import only essential components
try:
    from config.settings import settings
    from agents.research_agent import ResearchAgent
    from agents.blog_writer_agent import BlogWriterAgent
except ImportError as e:
    st.error(f"Import Error: {e}")
    st.info("Make sure all files are in place and virtual environment is activated")
    st.stop()

# Page config
st.set_page_config(
    page_title="Content Pipeline - Prototype",
    page_icon="🧪",
    layout="wide"
)

def main():
    """Main prototype application"""
    
    # Header
    st.title("🧪 Content Pipeline Prototype")
    st.markdown("**Testing Core Functionality**: Research → Blog Writing")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Prototype Info")
        
        # API Key check
        if not settings.GEMINI_API_KEY:
            st.error("⚠️ API Key Missing!")
            st.info("Add GEMINI_API_KEY to .env file")
            st.stop()
        else:
            st.success("✅ API Key Found")
        
        st.markdown("---")
        st.markdown("""
        **This prototype tests:**
        - ✅ Research Agent (Web Search)
        - ✅ Blog Writer Agent
        - ✅ Basic UI
        
        **Not included:**
        - SEO optimization
        - Video script
        - Social media posts
        - Quality checking
        """)
    
    # Main content
    st.header("📝 Test Content Generation")
    
    # Simple input form
    with st.form("test_form"):
        topic = st.text_input(
            "Enter a Topic:",
            placeholder="e.g., Benefits of Morning Exercise",
            help="Keep it simple for testing"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            audience = st.selectbox(
                "Audience:",
                ["General Audience", "Beginners", "Experts"]
            )
        with col2:
            tone = st.selectbox(
                "Tone:",
                ["Professional", "Casual", "Conversational"]
            )
        
        word_count = st.slider(
            "Target Length (words):",
            min_value=500,
            max_value=2000,
            value=1000,
            step=100
        )
        
        submit = st.form_submit_button(
            "🚀 Generate Content",
            type="primary",
            use_container_width=True
        )
    
    # Process form
    if submit:
        if not topic:
            st.error("⚠️ Please enter a topic")
            return
        
        st.markdown("---")
        st.subheader("🔄 Processing...")
        
        # Progress tracking
        progress_bar = st.progress(0)
        status = st.empty()
        
        try:
            # Step 1: Research
            status.info("🔍 Step 1/2: Researching topic...")
            progress_bar.progress(25)
            
            research_agent = ResearchAgent()
            research_start = time.time()
            
            research_result = research_agent.run({
                "topic": topic,
                "target_audience": audience
            })
            
            research_time = time.time() - research_start
            
            if research_result.get("error"):
                st.error(f"❌ Research failed: {research_result['error']}")
                return
            
            progress_bar.progress(50)
            status.success(f"✅ Research complete ({research_time:.1f}s)")
            time.sleep(0.5)
            
            # Step 2: Blog Writing
            status.info("✍️ Step 2/2: Writing blog post...")
            progress_bar.progress(60)
            
            blog_agent = BlogWriterAgent()
            blog_start = time.time()
            
            blog_result = blog_agent.run({
                "research_data": research_result,
                "topic": topic,
                "tone": tone,
                "target_audience": audience,
                "word_count": word_count
            })
            
            blog_time = time.time() - blog_start
            
            if blog_result.get("error"):
                st.error(f"❌ Blog writing failed: {blog_result['error']}")
                return
            
            progress_bar.progress(100)
            status.success(f"✅ Blog complete ({blog_time:.1f}s)")
            
            # Display results
            st.markdown("---")
            st.header("📊 Results")
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("⏱️ Total Time", f"{research_time + blog_time:.1f}s")
            with col2:
                st.metric("📝 Word Count", len(blog_result['blog_post'].split()))
            with col3:
                st.metric("🔍 Research Time", f"{research_time:.1f}s")
            with col4:
                st.metric("✍️ Writing Time", f"{blog_time:.1f}s")
            
            st.markdown("---")
            
            # Results tabs
            tab1, tab2 = st.tabs(["📝 Blog Post", "🔍 Research Data"])
            
            with tab1:
                st.subheader("Generated Blog Post")
                st.markdown(blog_result['blog_post'])
                
                st.download_button(
                    "📥 Download Blog Post",
                    data=blog_result['blog_post'],
                    file_name=f"{topic.replace(' ', '_')}_blog.md",
                    mime="text/markdown"
                )
            
            with tab2:
                st.subheader("Research Findings")
                
                research_data = research_result
                
                if research_data.get("overview"):
                    st.write("**Overview:**")
                    st.write(research_data["overview"])
                
                if research_data.get("key_findings"):
                    st.write("**Key Findings:**")
                    for finding in research_data["key_findings"][:5]:
                        st.write(f"- {finding}")
                
                if research_data.get("trends"):
                    st.write("**Trends:**")
                    for trend in research_data["trends"][:3]:
                        st.write(f"- {trend}")
                
                with st.expander("📊 Full Research Data"):
                    st.json(research_data)
            
            # Success message
            st.success("🎉 Prototype test successful! Core functionality is working.")
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.exception(e)
            status.error("Failed - see error above")


if __name__ == "__main__":
    try:
        settings.validate()
        main()
    except ValueError as e:
        st.error(str(e))
        st.info("Please configure GEMINI_API_KEY in .env file")
    except Exception as e:
        st.error(f"Startup error: {str(e)}")