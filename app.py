"""
Content Pipeline Agent - Streamlit Application
Main entry point for the web interface
"""
import streamlit as st
import time
from datetime import datetime
import json

from config.settings import settings
from utils.state import SessionManager, PipelineState
from agents.orchestrator import PipelineOrchestrator

# Page configuration
st.set_page_config(
    page_title="AI Content Pipeline",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'session_manager' not in st.session_state:
    st.session_state.session_manager = SessionManager()
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = PipelineOrchestrator()
if 'current_state' not in st.session_state:
    st.session_state.current_state = None


def main():
    """Main application function"""
    
    # Header
    st.title("🚀 AI Content Pipeline Agent")
    st.markdown("**Blog-First Content Creation** | Powered by Gemini")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # API Key validation
        if not settings.GEMINI_API_KEY:
            st.error("⚠️ GEMINI_API_KEY not set!")
            st.info("Please set your API key in the .env file")
            st.stop()
        else:
            st.success("✅ API Key configured")
        
        st.markdown("---")
        
        # About section
        st.header("ℹ️ About")
        st.markdown("""
        This AI agent automates your entire content creation pipeline:
        
        1. 🔍 **Research** - Gathers current information
        2. ✍️ **Blog Writing** - Creates full blog post
        3. 🎯 **SEO Optimization** - Generates metadata
        4. 🎬 **Video Script** - Repurposes for YouTube
        5. 📱 **Social Media** - Creates platform posts
        6. ✅ **Quality Check** - Validates everything
        
        **Time Saved:** ~6-7 hours per content piece
        """)
        
        st.markdown("---")
        
        # History
        st.header("📚 Session History")
        sessions = st.session_state.session_manager.list_sessions()
        if sessions:
            st.write(f"Total sessions: {len(sessions)}")
        else:
            st.write("No previous sessions")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 Step 1: Configure Your Content")
        
        # Input form
        with st.form("content_config"):
            topic = st.text_input(
                "Topic *",
                placeholder="e.g., AI in Healthcare 2025",
                help="What topic should the content be about?"
            )
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                audience = st.selectbox(
                    "Target Audience",
                    options=settings.AUDIENCE_OPTIONS,
                    index=0
                )
            
            with col_b:
                tone = st.selectbox(
                    "Tone",
                    options=settings.TONE_OPTIONS,
                    index=0
                )
            
            word_count = st.slider(
                "Target Word Count",
                min_value=500,
                max_value=3000,
                value=1500,
                step=100,
                help="Approximate length of the blog post"
            )
            
            submit_button = st.form_submit_button(
                "🎯 Generate Content",
                type="primary",
                use_container_width=True
            )
        
        # Process form submission
        if submit_button:
            if not topic:
                st.error("⚠️ Please enter a topic")
            else:
                # Create new session
                session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                state = st.session_state.session_manager.create_session(
                    session_id=session_id,
                    topic=topic,
                    target_audience=audience,
                    tone=tone,
                    word_count=word_count
                )
                
                st.session_state.current_state = state
                
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def update_progress(step: str, progress: float):
                    """Callback to update UI"""
                    progress_bar.progress(int(progress))
                    status_text.text(f"⏳ {step}...")
                
                # Run pipeline
                try:
                    with st.spinner("🚀 Running content pipeline..."):
                        final_state = st.session_state.orchestrator.run_pipeline(
                            state=state,
                            progress_callback=update_progress
                        )
                        st.session_state.current_state = final_state
                    
                    status_text.text("✅ Pipeline complete!")
                    progress_bar.progress(100)
                    time.sleep(1)
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Pipeline failed: {str(e)}")
                    status_text.text(f"Error: {str(e)}")
    
    with col2:
        st.header("📊 Pipeline Metrics")
        
        if st.session_state.current_state and st.session_state.current_state.is_complete:
            state = st.session_state.current_state
            metrics = state.get_metrics()
            
            st.metric("⏱️ Time Saved", f"{metrics['time_saved_hours']:.1f} hours")
            st.metric("🎯 Quality Score", f"{metrics['quality_score']}/100")
            st.metric("📚 Sources Used", metrics['sources_count'])
            st.metric("📝 Blog Word Count", metrics['word_count_blog'])
            
            st.markdown("---")
            
            # Execution times
            with st.expander("⚙️ Agent Execution Times"):
                for agent, duration in state.execution_times.items():
                    st.text(f"{agent}: {duration:.2f}s")
        else:
            st.info("Run the pipeline to see metrics")
    
    # Results section
    if st.session_state.current_state and st.session_state.current_state.is_complete:
        st.markdown("---")
        st.header("📋 Step 2: Your Generated Content")
        
        state = st.session_state.current_state
        
        # Create tabs for different outputs
        tabs = st.tabs([
            "📝 Blog Post",
            "🎯 SEO Metadata",
            "🎬 Video Script",
            "📱 Social Media",
            "🔍 Research",
            "✅ Quality Report"
        ])
        
        # Blog Post Tab
        with tabs[0]:
            st.subheader("Blog Post")
            st.markdown(state.blog_post)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.download_button(
                    "📥 Download Markdown",
                    data=state.blog_post,
                    file_name=f"{state.topic.replace(' ', '_')}_blog.md",
                    mime="text/markdown"
                )
            with col2:
                if st.button("📋 Copy to Clipboard"):
                    st.code(state.blog_post, language="markdown")
        
        # SEO Tab
        with tabs[1]:
            st.subheader("SEO Metadata")
            
            seo = state.seo_metadata
            
            st.text_input("SEO Title", value=seo.get("seo_title", ""), disabled=True)
            st.text_area("Meta Description", value=seo.get("meta_description", ""), disabled=True)
            st.text_input("URL Slug", value=seo.get("url_slug", ""), disabled=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Focus Keywords:**")
                for kw in seo.get("focus_keywords", [])[:5]:
                    st.write(f"- {kw}")
            
            with col2:
                st.write("**Readability:**")
                readability = seo.get("readability", {})
                st.write(f"- Score: {readability.get('readability_score', 'N/A')}/100")
                st.write(f"- Level: {readability.get('reading_level', 'N/A')}")
                st.write(f"- Avg words/sentence: {readability.get('avg_words_per_sentence', 'N/A')}")
            
            st.download_button(
                "📥 Download SEO Data",
                data=json.dumps(seo, indent=2),
                file_name="seo_metadata.json",
                mime="application/json"
            )
        
        # Video Script Tab
        with tabs[2]:
            st.subheader("Video Script")
            
            if state.video_script:
                st.text_area(
                    "Script Content",
                    value=state.video_script,
                    height=400,
                    disabled=True
                )
                
                st.download_button(
                    "📥 Download Script",
                    data=state.video_script,
                    file_name=f"{state.topic.replace(' ', '_')}_script.txt",
                    mime="text/plain"
                )
            else:
                st.info("No video script generated")
        
        # Social Media Tab
        with tabs[3]:
            st.subheader("Social Media Posts")
            
            social = state.social_media_posts
            
            if social:
                # Twitter
                with st.expander("🐦 Twitter/X", expanded=True):
                    st.text_area(
                        "Twitter Thread",
                        value=social.get("twitter", ""),
                        height=200,
                        disabled=True
                    )
                
                # LinkedIn
                with st.expander("💼 LinkedIn", expanded=False):
                    st.text_area(
                        "LinkedIn Post",
                        value=social.get("linkedin", ""),
                        height=200,
                        disabled=True
                    )
                
                # Instagram
                with st.expander("📸 Instagram", expanded=False):
                    st.text_area(
                        "Instagram Caption",
                        value=social.get("instagram", ""),
                        height=200,
                        disabled=True
                    )
                
                # Facebook
                with st.expander("👥 Facebook", expanded=False):
                    st.text_area(
                        "Facebook Post",
                        value=social.get("facebook", ""),
                        height=150,
                        disabled=True
                    )
                
                st.download_button(
                    "📥 Download All Social Posts",
                    data=json.dumps(social, indent=2),
                    file_name="social_media_posts.json",
                    mime="application/json"
                )
            else:
                st.info("No social media posts generated")
        
        # Research Tab
        with tabs[4]:
            st.subheader("Research Data")
            
            research = state.research_data
            
            if research:
                st.write("**Overview:**")
                st.write(research.get("overview", "N/A"))
                
                st.write("**Key Findings:**")
                for finding in research.get("key_findings", [])[:10]:
                    st.write(f"- {finding}")
                
                with st.expander("📊 Full Research Data"):
                    st.json(research)
            else:
                st.info("No research data available")
        
        # Quality Report Tab
        with tabs[5]:
            st.subheader("Quality Report")
            
            quality = state.quality_report
            
            if quality:
                st.metric("Overall Quality Score", f"{quality.get('overall_score', 0)}/100")
                
                st.write("**Category Scores:**")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"- Content Quality: {quality.get('content_quality', {}).get('score', 0)}/100")
                    st.write(f"- Factual Accuracy: {quality.get('factual_accuracy', {}).get('score', 0)}/100")
                    st.write(f"- SEO Optimization: {quality.get('seo_optimization', {}).get('score', 0)}/100")
                
                with col2:
                    st.write(f"- Audience Alignment: {quality.get('audience_alignment', {}).get('score', 0)}/100")
                    st.write(f"- Engagement Potential: {quality.get('engagement_potential', {}).get('score', 0)}/100")
                
                with st.expander("📋 Detailed Evaluation"):
                    st.text(quality.get("raw_evaluation", "No detailed evaluation available"))
            else:
                st.info("No quality report available")
        
        # Download all button
        st.markdown("---")
        if st.button("📦 Download All Content (JSON)", type="primary"):
            all_data = state.to_dict()
            st.download_button(
                "📥 Click to Download",
                data=json.dumps(all_data, indent=2),
                file_name=f"{state.topic.replace(' ', '_')}_complete.json",
                mime="application/json"
            )


if __name__ == "__main__":
    try:
        settings.validate()
        main()
    except ValueError as e:
        st.error(str(e))
        st.info("Please configure your GEMINI_API_KEY in the .env file")