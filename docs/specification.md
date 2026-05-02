| **University of Batna 2**<br><br>**Department of Computer Science**<br><br>**Module:** **Identity & Access Management** | **Teacher:** **Oussama HARKATI.**<br><br>**E-mail:** [oussama19harkati@gmail.com](mailto:oussama19harkati@gmail.com) |
| ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |

**Practical Works**

**PROJECT 1: IDENTIFICATION SYSTEM**

**PROJECT CONTEXT**

The university currently hosts **15,500 students**, **1,250 faculty members**, and **800 administrative staff**.

**Objective:** Build a simple identity management system for a university department. You need to store information about students, teachers, and staff. Each person gets a unique ID. You should be able to create, view, search, update, and deactivate identities. No authentication, no authorization, no complex workflows. Just pure identity management.

- **USER TYPES TO MANAGE**

| **Category**           | **Sub-category**    | **Volume**                                  | **Specificities**                                 |
| ---------------------- | ------------------- | ------------------------------------------- | ------------------------------------------------- |
| **Students**           | Undergraduate       | 12,000                                      | Enrollment in September, duration 3-5 years       |
| Continuing Education   | 2,000               | Enrollment year-round, flexible duration    |
| PhD Candidates         | 1,000               | Duration 3-6 years, supervised by professor |
| International/Exchange | 500                 | Temporary stay (6-24 months)                |
| **Faculty**            | Tenured             | 800                                         | Permanent contract, multiple departments possible |
| Adjunct/Part-time      | 400                 | Hourly contract, per semester               |
| Visiting Researchers   | 50                  | Temporary stay (1-12 months)                |
| **Staff**              | Administrative      | 500                                         | Permanent contract, specific services             |
| Technical              | 200                 | Permanent contract, labs/workshops          |
| Temporary              | 100                 | Fixed-term contract, replacements           |
| **External**           | Contractors/Vendors | Variable                                    | Temporary access, specific needs                  |
| Alumni                 | Unlimited           | Limited access (alumni network)             |

- **DATA TO COLLECT BY CATEGORY**
  - **Common Data for ALL Individuals**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ol><li><strong>Full Name (First Name, Last Name)</strong></li><li><strong>Date of Birth</strong></li><li><strong>Place of Birth</strong></li><li><strong>Nationality</strong></li><li><strong>Gender</strong></li><li><strong>Personal Email Address</strong></li><li><strong>Phone Number</strong></li></ol></th></tr></tbody></table></div>

- 1. **Student-Specific Data**

<div class="joplin-table-wrapper"><table><tbody><tr><th><p><strong>Academic Information</strong></p><ol><li><strong>ID Number</strong></li><li><strong>High School Diploma: type, year, honors</strong></li><li><strong>Chosen Major/Program</strong></li><li><strong>Entry Year</strong></li><li><strong>Status (active, suspended, graduated, expelled)</strong></li><li><strong>Faculty and Department</strong></li><li><strong>Group</strong></li></ol><p><strong>Financial Information</strong></p><ol><li><strong>Scholarship Status (yes/no)</strong></li></ol></th></tr></tbody></table></div>

- 1. **Faculty-Specific Data**

<div class="joplin-table-wrapper"><table><tbody><tr><th><p><strong>Professional Information</strong></p><ol><li><strong>Rank (Professor, Associate Prof, Assistant Prof, etc.)</strong></li><li><strong>Employment Category</strong></li><li><strong>Appointment Start Date</strong></li><li><strong>Primary Department</strong></li><li><strong>Secondary Departments</strong></li><li><strong>Office (building, floor, room number)</strong></li><li><strong>PhD Institution</strong></li><li><strong>Research Areas</strong></li><li><strong>Habilitation to Supervise Research - yes/no</strong></li></ol><p><strong>Contract Information</strong></p><ol><li><strong>Contract Type</strong></li><li><strong>Contract Start Date</strong></li><li><strong>Contract End Date</strong></li><li><strong>Teaching Hours</strong></li></ol></th></tr></tbody></table></div>

- 1. **Staff-Specific Data**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ol><li><strong>Assigned Department/Service</strong></li><li><strong>Job Title</strong></li><li><strong>Grade</strong></li><li><strong>Date of Entry to University</strong></li></ol></th></tr></tbody></table></div>

- **IDENTIFIER MANAGEMENT RULES**
  - **Unique Identifier Format**

Each person must have a unique identifier in the format: \[TYPE\]\[YEAR\]\[NUMBER\]

Student → STU202400001 to STU202415000

Faculty → FAC202400001 to FAC202401200

Staff → STF202400001 to STF202400800

PhD Student → PHD202400001 to PHD202401000

Temporary → TMP202400001 to TMP202400500

**Rule:** The identifier never changes, even if the person changes status (e.g., a student becoming faculty retains their STUDENT account but will have a second FACULTY account).

- 1. **Validation Rules**

<div class="joplin-table-wrapper"><table><tbody><tr><th><p><strong>During account creation</strong></p><ol><li><strong>First name and last name must have at least 2 characters for each</strong></li><li><strong>Email must be valid and unique</strong></li><li><strong>Minimum age is 16 for students</strong></li><li><strong>Phone number must be valid (only numbers)</strong></li><li><strong>No mandatory field can be empty</strong></li><li><strong>Date of birth cannot be in the future</strong></li></ol></th></tr></tbody></table></div>

- 1. **Identity life cycle**

<div class="joplin-table-wrapper"><table><tbody><tr><th><p><strong>POSSIBLE STATUSES</strong></p><ol><li><strong>Pending → Initial creation, documents under verification</strong></li><li><strong>Active → Operational account</strong></li><li><strong>Suspended → Temporary block (incident, non-payment)</strong></li><li><strong>Inactive → No longer affiliated (graduated, resigned)</strong></li><li><strong>Archived → Account deleted, legal retention</strong></li></ol><p><strong>ALLOWED TRANSITIONS</strong></p><ol><li><strong>Pending → Active (after verification)</strong></li><li><strong>Active → Suspended (administrative decision)</strong></li><li><strong>Suspended → Active (resolution)</strong></li><li><strong>Active → Inactive (end of affiliation)</strong></li><li><strong>Inactive → Archived (after 5 years)</strong></li></ol></th></tr></tbody></table></div>

- **NEW IDENTITY REGISTRATION**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ol><li><strong>User selects (Student, Faculty, …)</strong></li><li><strong>Fills form</strong></li><li><strong>System generates ID</strong></li><li><strong>System saves to database</strong></li><li><strong>Confirmation message shown</strong></li></ol></th></tr></tbody></table></div>

- **EXPECTED FUNCTIONALITIES**
  - **Creation Interface**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li><strong>Duplicate check (name + date of birth)</strong></li><li><strong>Real-time field validation</strong></li><li><strong>Automatic identifier generation</strong></li><li><strong>Confirmation email sending</strong></li></ul></th></tr></tbody></table></div>

- 1. **Search Interface**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li><strong>Multi-criteria search (name, date, department, etc.)</strong></li><li><strong>Filters by status, type, year</strong></li><li><strong>Detailed person view (all information)</strong></li></ul></th></tr></tbody></table></div>

- 1. **Management Interface**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li><strong>Information modification</strong></li><li><strong>Status change</strong></li></ul></th></tr></tbody></table></div>

- **USE CASE EXAMPLES**

**Case 1: New Student Enrollment**

"We have 2000 new high school graduates arriving in September. I need to enter their information and generate their student ID cards before the start of the academic year."

**Case 2: Status Change**

"Dr. Smith was a faculty member and has just been appointed Department Head. I need to update their profile with new responsibilities without losing historical data."

**Case 3: Searching for an Alumnus**

"An employer requests a degree verification for Mr. Johnson (class of 2015). I need to quickly find his file even though he is no longer in the active directory."

- **ACCEPTANCE CRITERIA**

The project will be validated if

- We can create accounts for each user type
- All mandatory fields are properly validated
- Search works on all key criteria
- Modification history is tracked
- Identifiers are unique and follow the format
- Interface is usable by non-technical staff

| **Criterion**         | **Points** | **Description**                        |
| --------------------- | ---------- | -------------------------------------- |
| **Database schema**   | 4          | Created correctly with relationships   |
| **ID generation**     | 2          | Unique IDs generated in correct format |
| **Create operation**  | 3          | Can create all user types              |
| **Read operation**    | 2          | Can view individual users              |
| **Update operation**  | 2          | Can edit user information              |
| **Delete/Deactivate** | 2          | Can change status to inactive          |
| **Search**            | 2          | Can find users by name/email           |
| **Interface**         | 2          | Forms work and are usable              |
| **Code quality**      | 1          | Clean, commented code                  |