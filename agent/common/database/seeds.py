"""Database seed data for testing"""


DUMMY_CANDIDATES = [
    {
        "full_name": "John Smith",
        "email": "john.smith@email.com",
        "phone": "+1-555-0101",
        "location": "San Francisco, CA",
        "summary": "Senior Software Engineer with 8+ years of experience in cloud infrastructure and security",
        "skills": "Python, Java, AWS, Kubernetes, Docker, Security Auditing",
        "experiences": "Lead Security Engineer at TechCorp (2020-Present), Software Engineer at CloudSys (2018-2020), Junior Developer at StartupXYZ (2016-2018)",
        "education": "BS Computer Science, University of California",
        "certifications": "AWS Security Specialty, Certified Ethical Hacker, CISSP",
        "raw_text": "John Smith - Senior Security Engineer with expertise in cloud security",
    },
    {
        "full_name": "Sarah Johnson",
        "email": "sarah.johnson@email.com",
        "phone": "+1-555-0102",
        "location": "New York, NY",
        "summary": "Cybersecurity Specialist with 6+ years of experience in threat detection and vulnerability management",
        "skills": "Threat Detection, Vulnerability Assessment, Penetration Testing, SIEM, Python, C++",
        "experiences": "Senior Security Analyst at SecureNet (2021-Present), Security Analyst at DefendCorp (2019-2021), Intern at CyberShield (2018-2019)",
        "education": "MS Information Security, NYU",
        "certifications": "OSCP, CCNA Security, Security+",
        "raw_text": "Sarah Johnson - Cybersecurity Specialist focused on threat detection",
    },
    {
        "full_name": "Michael Chen",
        "email": "michael.chen@email.com",
        "phone": "+1-555-0103",
        "location": "Seattle, WA",
        "summary": "DevSecOps Engineer with 7+ years of experience integrating security into CI/CD pipelines",
        "skills": "DevOps, Security, Jenkins, GitLab CI, Terraform, Container Security, Compliance",
        "experiences": "Principal DevSecOps Engineer at CloudGuard (2021-Present), DevSecOps Engineer at PipelineInc (2019-2021), DevOps Engineer at ToolsLabs (2017-2019)",
        "education": "BS Information Systems, University of Washington",
        "certifications": "CKA, Certified Kubernetes Security Specialist, AWS DevOps Engineer",
        "raw_text": "Michael Chen - DevSecOps Engineer specializing in security automation",
    },
    {
        "full_name": "Emily Rodriguez",
        "email": "emily.rodriguez@email.com",
        "phone": "+1-555-0104",
        "location": "Austin, TX",
        "summary": "Security Architect with 9+ years of experience designing enterprise security solutions",
        "skills": "Architecture, Risk Management, Identity & Access Management, Security Strategy, Compliance",
        "experiences": "Security Architect at EnterpriseGuard (2022-Present), Senior Security Engineer at ArchSec (2020-2022), Security Engineer at BuildSec (2017-2020)",
        "education": "MS Cybersecurity, University of Texas",
        "certifications": "CISSP, CISM, CCSK, AWS Solutions Architect",
        "raw_text": "Emily Rodriguez - Security Architect specializing in enterprise solutions",
    },
    {
        "full_name": "David Thompson",
        "email": "david.thompson@email.com",
        "phone": "+1-555-0105",
        "location": "Boston, MA",
        "summary": "AI Security Researcher with 5+ years of experience in machine learning-based threat detection",
        "skills": "Machine Learning, Python, TensorFlow, Threat Analysis, Data Science, Anomaly Detection",
        "experiences": "AI Security Researcher at ThreatAI (2021-Present), Data Scientist at SecureML (2020-2021), Research Assistant at MIT (2018-2020)",
        "education": "PhD Computer Science, MIT",
        "certifications": "Certified Data Scientist, Advanced Security Practitioner",
        "raw_text": "David Thompson - AI Security Researcher focused on ML-based threat detection",
    },
]

DUMMY_POSITIONS = [
    {
        "title": "Senior Security Engineer",
        "description": "We are seeking a Senior Security Engineer to join our growing security team. You will be responsible for designing and implementing security solutions, conducting security audits, and managing security infrastructure. Required: 5+ years of experience in security, cloud expertise (AWS/Azure), and strong knowledge of security best practices.",
        "location": "San Francisco, CA",
        "department": "Security",
    },
    {
        "title": "DevSecOps Engineer",
        "description": "Join our DevSecOps team to help us secure our entire software development pipeline. You will integrate security tools into CI/CD pipelines, automate security testing, and implement container security solutions. Required: 3+ years of DevOps experience, strong understanding of containerization, and security mindset.",
        "location": "Seattle, WA",
        "department": "Infrastructure & Security",
    },
]

DUMMY_MATCHES = [
    # Matches for Senior Security Engineer position (position_id=1)
    {"position_id": 1, "candidate_id": 1, "score": 0.95, "classification": "Excellent Match"},
    {"position_id": 1, "candidate_id": 4, "score": 0.88, "classification": "Strong Match"},
    {"position_id": 1, "candidate_id": 2, "score": 0.76, "classification": "Good Match"},
    {"position_id": 1, "candidate_id": 3, "score": 0.65, "classification": "Moderate Match"},
    {"position_id": 1, "candidate_id": 5, "score": 0.54, "classification": "Weak Match"},
    
    # Matches for DevSecOps Engineer position (position_id=2)
    {"position_id": 2, "candidate_id": 3, "score": 0.97, "classification": "Excellent Match"},
    {"position_id": 2, "candidate_id": 1, "score": 0.81, "classification": "Strong Match"},
    {"position_id": 2, "candidate_id": 4, "score": 0.72, "classification": "Good Match"},
    {"position_id": 2, "candidate_id": 5, "score": 0.68, "classification": "Good Match"},
    {"position_id": 2, "candidate_id": 2, "score": 0.45, "classification": "Weak Match"},
]
