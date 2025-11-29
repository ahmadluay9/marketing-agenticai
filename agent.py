import os
import json
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool, ScrapeWebsiteTool

load_dotenv()

def process_competitor_analysis(competitor, audience, topic):
    """
    Fungsi ini menerima input data dan API Key, lalu menjalankan CrewAI.
    """
    file_path = r'D:\Projects\marketing-agenticai\credentials\sa-key.json'
    try:
        with open(file_path, 'r') as file:
            vertex_credentials = json.load(file)
        
        # Convert the credentials dictionary back to a JSON string
        # (CrewAI requires the string format for the 'vertex_credentials' parameter)
        vertex_credentials_json = json.dumps(vertex_credentials)
        
        # Optional: Extract Project ID for confirmation
        project_id = vertex_credentials.get("project_id")
        print(f"✅ Credentials loaded for Project ID: {project_id}")

    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        exit()
    
    # 1. Setup Environment Variables (Diterima dari Streamlit)
    os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY")
    
    # 2. Setup LLM & Tools
    # Kita inisialisasi di dalam fungsi agar API Key terupdate sesuai input user
    gemini = LLM(
        model="gemini-2.5-flash",
        temperature=0.1,
        vertex_credentials=vertex_credentials_json,
        project_id=project_id
    )

    search_tool = SerperDevTool()
    scrape_tool = ScrapeWebsiteTool()
    
    # 3. Define Agents
    researcher = Agent(
        role='Market Intelligence Analyst',
        goal='Melakukan audit kelemahan kompetitor secara cepat',
        backstory="Anda analis yang mencari fakta tentang harga dan keluhan user.",
        tools=[search_tool, scrape_tool],
        llm=gemini,
        verbose=False
    )
    
    writer = Agent(
        role='Report Specialist',
        goal='Merangkum temuan menjadi poin-poin strategi',
        backstory="Anda merangkum data teknis menjadi insight bisnis yang mudah dibaca.",
        llm=gemini,
        verbose=False
    )

    # 4. Define Tasks
    task_research = Task(
        description=f"""
        Riset tentang '{competitor}'. Fokus pada isu '{topic}'.
        Cari tahu apakah user '{audience}' mengeluhkan hal tersebut di tahun 2024/2025.
        """,
        expected_output="Ringkasan fakta dan link referensi.",
        agent=researcher
    )
    
    task_write = Task(
        description=f"""
        Buat laporan singkat '{competitor}' DALAM BAHASA INDONESIA.
        Format:
        ## Analisis: {competitor}
        * **Target:** {audience}
        * **Kelemahan:** [Isi hasil riset]
        * **Peluang:** [Isi strategi]
        """,
        expected_output="Laporan Markdown Bahasa Indonesia.",
        agent=writer
    )
    
    # 5. Execute Crew
    crew = Crew(
        agents=[researcher, writer],
        tasks=[task_research, task_write],
        process=Process.sequential,
        verbose=False
    )
    
    return crew.kickoff()