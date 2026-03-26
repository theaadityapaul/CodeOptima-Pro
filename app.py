import streamlit as st
import subprocess
import os
import graphviz

# ==========================================
# 1. SETUP & CONFIG
# ==========================================
st.set_page_config(page_title="CodeOptima Pro", layout="wide")

# Custom CSS for better styling
st.markdown("""
<style>
    .stTextArea textarea { font-family: 'Courier New', monospace; }
    .success-log { color: #2e7d32; font-weight: bold; }
    .error-log { color: #c62828; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================
def get_optimizer_path():
    """Gets the absolute path to the C executable"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "optimizer")

def run_c_optimizer(input_text):
    """Sends text to C backend and gets result"""
    exe_path = get_optimizer_path()
    
    # Check if compiled file exists
    if not os.path.exists(exe_path):
        return "", [f"❌ Error: C executable not found at {exe_path}. Did you run 'gcc optimizer.c -o optimizer'?"], False

    try:
        # Run C executable
        process = subprocess.Popen(
            [exe_path], 
            stdin=subprocess.PIPE, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Communicate (Send input, get output)
        stdout, stderr = process.communicate(input=input_text)
        
        if stderr:
            return "", [f"❌ Runtime Error: {stderr}"], False

        # Parse output (Logs vs Code)
        parts = stdout.split("---OUTPUT---")
        
        logs = parts[0].strip().split('\n') if len(parts) > 0 else []
        # Filter empty logs
        logs = [l for l in logs if l.strip()]
        
        final_code = parts[1].strip() if len(parts) > 1 else ""
        
        return final_code, logs, True

    except Exception as e:
        return "", [f"❌ Execution Failed: {str(e)}"], False

# ==========================================
# 3. UI LAYOUT
# ==========================================
st.title("⚡ CodeOptima Pro")
st.caption("Hybrid Engine: Python Frontend + C Backend")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 Input (3-Address Code)")
    default_code = """t1 = 10 + 20
t2 = t1 + 5
t3 = 99
a = t2 + 0"""
    
    raw_code = st.text_area("Source Code", value=default_code, height=300)
    
    if st.button("🚀 Optimize Code", type="primary"):
        st.session_state.run = True

with col2:
    st.subheader("✨ Optimized Output")
    
    # Only run if button clicked
    if st.session_state.get('run'):
        optimized_text, logs, success = run_c_optimizer(raw_code)
        
        if success:
            st.code(optimized_text, language="c")
            st.session_state.logs = logs
            st.session_state.opt_text = optimized_text
        else:
            for error in logs:
                st.error(error)

# ==========================================
# 4. LOGS & VISUALIZATION
# ==========================================
if st.session_state.get('run') and 'logs' in st.session_state:
    st.divider()
    
    # Optimization Logs
    st.subheader("🔍 Backend Logs")
    for log in st.session_state.logs:
        if "Constant" in log:
            st.markdown(f"<span class='success-log'>{log}</span>", unsafe_allow_html=True)
        elif "Dead" in log:
            st.markdown(f"<span class='error-log'>{log}</span>", unsafe_allow_html=True)
        else:
            st.text(log)

    # Visualization
    st.divider()
    st.subheader("📊 Flow Graph (Optimized)")
    
    graph = graphviz.Digraph()
    graph.attr(rankdir='LR')
    graph.node("Start", shape="oval", style="filled", color="#e1f5fe")
    
    last_node = "Start"
    
    # Parse optimized text for graph
    lines = st.session_state.opt_text.split('\n')
    for i, line in enumerate(lines):
        if not line.strip(): continue
        node_id = f"node_{i}"
        graph.node(node_id, label=line, shape="box")
        graph.edge(last_node, node_id)
        last_node = node_id
        
    graph.node("End", shape="oval", style="filled", color="#e1f5fe")
    graph.edge(last_node, "End")
    
    st.graphviz_chart(graph)