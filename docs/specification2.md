**PROJECT 2: AUTHENTICATION SYSTEM**

**PROJECT CONTEXT**

**Current Problems.**

- Students share passwords
- No way to prove who actually accessed a system
- No MFA for sensitive systems (grades, payroll)
- Can't track login history for security audits
- Password reset requires IT intervention

**Objective:** Implement a robust authentication system that verifies users' identity through multiple methods before granting access to university resources.

- **AUTHENTICATION REQUIREMENTS OVERVIEW**
  - **Authentication Levels**

| **Level** | **Name** | **Methods**                                  |
| --------- | -------- | -------------------------------------------- |
| **L1**    | Basic    | Password only                                |
| **L2**    | Standard | Password + SMS OTP                           |
| **L3**    | High     | Password + SMS OTP + TOTP                    |
| **L4**    | Critical | Password + SMS OTP + TOTP + Secret Question. |

- 1. **User Authentication**

| **User Type**   | **Default Level** | **Can Upgrade To**   | **Special Cases**                    |
| --------------- | ----------------- | -------------------- | ------------------------------------ |
| **Students**    | L1 (Basic)        | L2 (optional)        | International students: L2 mandatory |
| **Faculty**     | L2 (Standard)     | L3 (optional)        | Department heads: L3 mandatory       |
| **Admin Staff** | L2 (Standard)     | L3 (optional)        | HR/payroll staff: L3 mandatory       |
| **IT Admins**   | L4 (Critical)     | N/A                  | Always L4                            |
| **Researchers** | L2 (Standard)     | L3 (if grant-funded) | Lab access requires biometric        |
| **Contractors** | L1 (Basic)        | L2 (if approved)     | Temporary, expires automatically     |

- **AUTHENTICATION METHODS TO IMPLEMENT**
  - **Password Authentication (Mandatory for All)**

**Password Policy**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li><strong>Length: </strong>Minimum 8 characters, maximum 64</li><li><strong>Complexity: </strong>Must contain 3 of 4 categories</li><li><strong>Uppercase letters (A-Z)</strong></li><li><strong>Lowercase letters (a-z)</strong></li><li><strong>Numbers (0-9)</strong></li><li><strong>Special characters (!@#$%^&amp;*)</strong></li><li><strong>History: </strong>Cannot use last 5 passwords</li><li><strong>Failed attempts: </strong>Lock after 5 failures for 30 minutes</li><li><strong>First login: </strong>Must change password immediately</li><li><strong>Personal info: </strong>Cannot contain name, username, birthdate</li></ul></th></tr></tbody></table></div>

**Password Storage Requirements**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li><strong>Hash algorithm: </strong>bcrypt with cost factor 12</li><li><strong>Salt: </strong>Unique per password</li></ul></th></tr></tbody></table></div>

- 1. **Multi-Factor Authentication Methods**

**Method A**

**TOTP (Time-based One-Time Password)**

**Algorithm:** HMAC-SHA1

**Time step:** 60 seconds

**Code length:** 6 digits

**Setup:** QR code provisioning

**Recovery:** 10 backup codes (one-time use)

**Method B**

**SMS/Email OTP**

**Code length:** 8 digits

**Validity:** 5 minutes

**Rate limit:** Maximum 3 requests per hour

**Resend:** Cooldown 60 seconds

**Invalid attempts:** Block after 3 failures

**Template:** "Your university verification code is: {code}. Valid for 5 minutes."

**Method C**

<div class="joplin-table-wrapper"><table><tbody><tr><th><p><strong>Security Questions</strong></p><p><strong>Questions: </strong>User selects 2 from pool of 3</p><p><strong>Answers: </strong>Case-insensitive hashed</p><p><strong>Storage: </strong>bcrypt hashed, not encrypted</p><p><strong>Use: </strong>Password reset OR second factor</p><p><strong>Attempts: </strong>3 max, then lockout</p><p><strong>Sample questions</strong></p><ul><li><strong>What was your first pet's name?</strong></li><li><strong>In which city were you born?</strong></li><li><strong>What was your childhood nickname?</strong></li></ul></th></tr></tbody></table></div>

- **Usability**
  - **Authentication**

| **Function** | **Description**               |
| ------------ | ----------------------------- |
| **Login**    | Authenticate with credentials |
| **Logout**   | End current session           |
| **Session**  | Get current session info      |

- 1. **Password Management**

| **Function** | **Description**         |
| ------------ | ----------------------- |
| **Change**   | Change password         |
| **Validate** | Check password strength |

- 1. **Login History & Monitoring**

| **Function** | **Description**           |
| ------------ | ------------------------- |
| **History**  | Get user's login history  |
| **Recent**   | Get recent login attempts |

- 1. **Administrative (Auth Admin)**

| **Function** | **Description**               |
| ------------ | ----------------------------- |
| **Users**    | List user auth status         |
| **Details**  | Get user's auth details       |
| **Unlock**   | Unlock account                |
| **Audit**    | View authentication audit log |

- **AUTHENTICATION FLOWS**
  - **First Login Flow**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li>User receives temporary password via email</li><li>User logs in with temporary password</li><li>System detects first login flag</li><li>Force password change immediately</li><li>Show password change form</li><li>User enters</li></ul><ol><li>Current password (temp)</li><li>New password</li><li>Confirm new password</li></ol><ul><li>Validate new password against</li><li>Check password history</li><li>Update password</li><li>If user requires MFA Force MFA setup</li><li>Clear first login flag</li><li>Grant access</li></ul></th></tr></tbody></table></div>

- 1. **Standard Login Flow (L1 - Basic)**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ul><li>User → Login Form</li></ul><p>Enter username &amp; password</p><ul><li>Validate credentials</li></ul><p>If valid → Create session (L1 level)</p><p>└── If invalid → Increment failed counter</p><p>└── Failed &gt;= 3 → Lock account 30 min</p><ul><li>Log login attempt (success/failure)</li></ul></th></tr></tbody></table></div>

- 1. **MFA Login Flow (L2/L3/L4 - Standard/High/Critical)**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ol><li>After password validation → MFA Required</li><li>Check user's configured MFA methods</li><li>If only one → Use that method</li><li>If multiple methods</li></ol><p>[SMS/Email]</p><ul><li>User enters OTP</li><li>Verify OTP</li></ul><p>[TOTP]</p><ul><li>Show QR code</li><li>User enters 6-digit code</li><li>Verify TOTP</li></ul><p>[Security Question]</p><ul><li>User answers the question</li><li>Verify response</li></ul><ol><li>If MFA Success → Create session (L2/L3/L4 level)</li></ol><p>If MFA Failure → Log attempt, retry or fallback</p></th></tr></tbody></table></div>

- 1. **Password Reset Flow**

<div class="joplin-table-wrapper"><table><tbody><tr><th><ol><li>User clicks "Forgot Password"</li><li>Enter username/email</li><li>Verify user exists</li><li>Send reset token to registered email</li><li>User clicks link in email</li><li>Verify token (expires in 1 hour)</li><li>Show password reset form</li><li>User enters new password (meets policy)</li><li>Validate password strength</li><li>Check password history (not last 5)</li><li>Update password in database</li><li>Invalidate all active sessions</li><li>Send confirmation email</li><li>Redirect to login</li></ol></th></tr></tbody></table></div>

- **SECURITY REQUIREMENTS**
  - **Password Security**

- Never transmit password in plain text (HTTPS only)
- Hash with bcrypt (cost 12 minimum)
- Salt must be unique per password
- Rate limit password attempts
  - **Audit Requirements**

**Every authentication event must log**

- Timestamp (UTC)
- Identity ID
- Success/failure
- IP address
- MFA used (Y/N)
- Failure reason (if applicable)
- Session ID (for successful logins)

- **USER INTERFACES**
  - **Login Page**

Username/email field

Password field (with show/hide toggle)

"Forgot password?" link

"Remember me" checkbox

- 1. **Security Dashboard (User View)**

Current authentication level

Login history timeline

Password age and last change

- 1. **Admin Dashboard**

User authentication status overview

MFA methods enabled/disabled

Authentication audit log viewer

Failed login attempts monitor

Password policy configuration

Authentication reports

- **NOTIFICATIONS & ALERTS**
  - **Password Changed Alert**

Subject: Your password was changed

Dear {name},

Your university account password was successfully changed.

Time: {timestamp}

IP Address: {ip_address}

If you did not make this change, please reset your password immediately.

- 1. **SMS Templates**

University security code: {code}. Valid for {minutes}.

Never share this code.

- **ACCEPTANCE CRITERIA**

| **Criterion**                                              | **Points** |
| ---------------------------------------------------------- | ---------- |
| **All user types** can log in with their credentials       | 1          |
| **Wrong credentials** show error message                   | 1          |
| **Account locks** after 5 failed attempts                  | 1          |
| **Passwords hashed** with bcrypt                           | 2          |
| **MFA methods** work as specified                          | 3          |
| User can **change password**                               | 1          |
| **Password policy** enforced                               | 1          |
| **Login history** is recorded and viewable                 | 2          |
| **Admin can** unlock accounts                              | 1          |
| **Security notifications** are sent on suspicious activity | 1          |
| **User Authentication management**                         | 1          |
| **Authentication flows work**                              | 2          |
| **Audit option**                                           | 2          |
| **Clear and friendly UI**                                  | 1          |