"""
Configuration for different validation sections.
Each section defines its required/optional columns and validation rules.
"""

from typing import List, Dict, Any


class SectionConfig:
    """Base configuration class for a validation section."""
    
    def __init__(self, name: str, display_name: str, required_columns: List[str], 
                 optional_columns: List[str] = None, description: str = ""):
        self.name = name
        self.display_name = display_name
        self.required_columns = required_columns
        self.optional_columns = optional_columns or []
        self.description = description
    
    def get_all_columns(self) -> List[str]:
        """Get all columns (required + optional)."""
        return self.required_columns + self.optional_columns


# Section configurations
TERMS_CONFIG = SectionConfig(
    name="Terms",
    display_name="Terms Validation",
    required_columns=['Term Name', 'Term Number', 'Week'],
    optional_columns=['Term Code', 'Is Default Term', 'Term Year', 'Season', 
                     'Term Order', 'Start Date', 'End Date'],
    description="Upload a CSV or Excel file containing Terms data. Required columns: Term Name, Term Number, Week."
)

PROGRAMS_CONFIG = SectionConfig(
    name="Programs",
    display_name="Programs Validation",
    required_columns=['M365 Dynamics Id', 'Name', 'Degree Type', 'University'],
    optional_columns=['Code'],
    description="Upload a CSV or Excel file containing Programs data. Required columns: M365 Dynamics Id, Name, Degree Type, University."
)

COHORTS_CONFIG = SectionConfig(
    name="Cohorts",
    display_name="Cohorts Validation",
    required_columns=['M365 Dynamics Id', 'Cohort Name', 'Program', 'Starting Term', 
                     'Ending Term', 'Rate perCredit', 'Revenue Percentage'],
    optional_columns=['Cohort Id'],
    description="Upload a CSV or Excel file containing Cohorts data. Required columns: M365 Dynamics Id, Cohort Name, Program, Starting Term, Ending Term, Rate perCredit, Revenue Percentage."
)

COURSES_CONFIG = SectionConfig(
    name="Courses",
    display_name="Courses Validation",
    required_columns=['M365 Dynamics Id', 'Course Name', 'Course Number', 'Number of Credits', 
                     'Program'],
    optional_columns=['Revenue Percentage', 'Rate per Credit'],
    description="Upload a CSV or Excel file containing Courses data. Required columns: M365 Dynamics Id, Course Name, Course Number, Number of Credits, Program."
)

STUDENT_DATA_CONFIG = SectionConfig(
    name="Student Data",
    display_name="Student Data Validation",
    required_columns=['Start Term', 'G28', 'Student Id', 'First Name', 'Last Name'],
    optional_columns=['Email'],
    description="Upload a CSV or Excel file containing Student Data. Required columns: Start Term, G28, Student Id, First Name, Last Name. Email is optional. Student Term is automatically generated from Start Term and G28."
)

COURSE_REGISTRATION_CONFIG = SectionConfig(
    name="Course Registration Data",
    display_name="Course Registration Data Validation",
    required_columns=['Student Id', 'Term', 'G28', 'SUBJ_CODE', 'COURSE_NUMBER', 'RSTS_DESC'],
    optional_columns=['Advisor', 'PTRM_Code', 'Grade'],
    description="Upload a CSV or Excel file containing Course Registration Data. Required columns: Student Id, Term, G28, SUBJ_CODE, COURSE_NUMBER, RSTS_DESC. Term format: YYYYTT (e.g., 202610 for Summer, 202620 for Fall, 202630 for Spring). G28: W/w = Term 1, Z = Term 2. Course Code is automatically generated from SUBJ_CODE + COURSE_NUMBER."
)

# Registry of all section configurations
SECTION_CONFIGS = {
    "Terms": TERMS_CONFIG,
    "Programs": PROGRAMS_CONFIG,
    "Cohorts": COHORTS_CONFIG,
    "Courses": COURSES_CONFIG,
    "Student Data": STUDENT_DATA_CONFIG,
    "Course Registration Data": COURSE_REGISTRATION_CONFIG
}


def get_section_config(section_name: str) -> SectionConfig:
    """Get configuration for a section."""
    return SECTION_CONFIGS.get(section_name)

