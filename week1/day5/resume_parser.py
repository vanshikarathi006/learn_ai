import os
import time
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")    

if not my_api_key:
    raise ValueError("API key environment variable is not set.")
client = Groq(api_key=my_api_key)   
model = "openai/gpt-oss-20b"
job_description = """Description 
Our company is hiring for a software development engineer. If you are looking for an exciting place to work, please take a look at the list of qualifications below.
Responsibilities for software development engineer
Part of a team that operationally owns its services
Work with cross-functional teams across the company to launch best in class technical solutions for the portal initiative
Lead the design reviews for your team and actively participate in design reviews of related software or other team software
Work with developers, managers and test engineers to define the quality and operational goals for the team
Fluency in Java and experience with CSS, JavaScript, AJAX, Perl
Experience in Linux and lean methadology
Qualifications for software development engineer
Mastery of the tools of the trade, including a strong foundation in object oriented programming languages (Java, C++), open-source technologies (Linux, Spring, Hibernate)
Experience in developing machine learning based applications
Experience in developing statistical modeling and processing big data in a scalable distributed services environment
Completed Bachelor’s degree in Computer Science or equivalent technical program providing a strong background in computer science basics such as data structures, sorting/searching algorithms, order analysis
Willingness to deeply understand the goals and challenges of both internal and external customers
Experience with designing, building and deploying complex, scalable, highly available systems
 """
class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None 
    education_requirements: list[str]
    responsibilities: list[str]
jobd_schema = JobD.model_json_schema()
system_prompt = f"""You are an expert HR assistant.
your job is to analyze job descriptions and extract structured information from them.
Return ONLY valid JSON matching this schema: 
{jobd_schema} 
IMPORTANT 
Do not return the schema itself.
Do not return fields like "properties", "title", or "type".
Fill the schema with actual values extracted from the job description.
If minimum_experience is not mentioned in the job description, return null for that field.
If information for a list is missing, return an empty list.
Do not invent information."""

user_prompt = f"""Analyze the following job description and extract structured information :
{job_description}"""

message_system = {
    "role": "system",
    "content": system_prompt
}

message_user = {
    "role": "user",
    "content": user_prompt
}

response_format = {
    "type": "json_object"
}

messages = [message_system, message_user]
response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
answer = response.choices[0].message.content
raw_json = answer

import json
job_data = json.loads(raw_json)
job = JobD(**job_data)
print(job.minimum_experience)
print(job.education_requirements)

class MatchResult(BaseModel):
    score: float
    details: dict
class Experience(BaseModel):
    company: str | None = None
    position: str | None = None
    duration: float | None = None
    description: str | None = None
    skills_used: list[str] = []
class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience: float | None = None
    education: list[str] = []
    experiences: list[Experience] = []
    skills: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []
resume_schema = Resume.model_json_schema()
def final_score(job, resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an HR recruiter.
    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Retun JSON matching this schema:
    {match_schema}
    Give me:
    1. Candidate name
    2. Matching skills
    3. Missing skills
    4. Whether experience requirements are met
    5. Overall score (0-100)
    6. A short final verdict 

    Keep the response concise and easy to read."""
    message = {
        "role": "user",
        "content": prompt
    }
    messages = [message]
    response_format = {
        "type": "json_object"
    }
    response = client.chat.completions.create(model=model, messages=messages, response_format={"type": "json_object"})
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)
def parse_resume(resume_text):
    system_prompt = f"""You are an expert resume parser.
    Extract information from the resume based on its meaning, not only based on exact section headings.
    Different resumes may use different headings.
    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships
    These may all contain relvent experience.
    Skills may also appear in the skills section, work experience, internships or projects.
    {resume_schema}
    Important:
    1. Do not invent information.
    2. If a value is missing , return null.
    3. If a list is missing, return an empty list.
    4. Include internships inside experience.
    5. Extract skills mentioned across the entire resume."""
    
    user_prompt = f"""Analyze the following resume and extract structured information :
    {resume_text}"""
    
    message_system = {
        "role": "system",
        "content": system_prompt
    }
    
    message_user = {
        "role": "user",
        "content": user_prompt
    }
    
    messages = [message_system, message_user]
    
    response_format = {
        "type": "json_object"
    }
    
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output  = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

import importlib

try:
    PdfReader = importlib.import_module("pypdf").PdfReader
except ModuleNotFoundError:
    try:
        PdfReader = importlib.import_module("PyPDF2").PdfReader
    except ModuleNotFoundError:
        raise ImportError("PDF support requires the 'pypdf' package (or 'PyPDF2').")

try:
    Document = importlib.import_module("docx").Document
except ModuleNotFoundError:
    raise ImportError("DOCX support requires the 'python-docx' package.")
def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text() 
        if page_text:
            text += page_text + "\n"
    return text
def read_docx(file_path):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph in document.paragraphs:
            text += paragraph.text + "\n"
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                text += cell.text + "\n"
    return text
def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    else:
        return None
    
resume_folder = Path("resumes")
all_results = []
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue
    print("\nProcessing resume:", file_path.name)
    resume_text = read_resume(file_path)
    parsed_resume = parse_resume(resume_text)
    time.sleep(5)
    result = final_score(job, parsed_resume) #llm call2
    time.sleep(5)
    print("Score:", result.score)
    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)
top_2 = all_results[:2]
worst_2 = all_results[-2:]


print("TOP 2 CANDIDATES")
for candidate in top_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])

print("LOWEST 2 CANDIDATES")
for candidate in worst_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )
    print(candidate["details"])