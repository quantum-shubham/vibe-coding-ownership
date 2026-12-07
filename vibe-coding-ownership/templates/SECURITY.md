# Security Guidelines

## 1. Threat Model (Lightweight)
- Attackers: external users, compromised accounts, insiders
- High-value assets: 
- Main attack surfaces: auth, file uploads, API, admin functions

## 2. Authentication
Provider: 
Methods: 
Session / token rules: short-lived + refresh preferred
MFA: 

## 3. Authorization
Roles: 
Permissions per role: 
Enforcement: always server-side
Prefer ownership checks where possible

## 4. Secrets
- Never hard-code credentials
- Never commit production secrets
- Never expose private secrets to the client
- Use environment variables or secret manager
- Rotate on any suspicion of leak

## 5. Environment Variables
Public: 
Private: 

## 6. API Security
Input validation: 
Rate limiting: 
CORS: 
Authentication + Authorization on every endpoint

## 7. Data Protection
Sensitive fields: 
Encryption at rest / in transit: 
Retention + deletion rules: 

## 8. Logging
Never log: passwords, API keys, tokens, sensitive PII
Always log: auth events, authorization failures, privilege changes, sensitive data access

## 9. File Uploads
Allowed types (allow-list only): 
Max size: 
Validate MIME + magic bytes
Store outside web root or private object storage
Random filenames – never trust user-supplied names
Malware scanning when handling untrusted files

## 10. Security Checklist (must pass before done)
- [ ] Authentication implemented
- [ ] Authorization enforced server-side
- [ ] Server-side validation on all inputs
- [ ] Secrets protected
- [ ] Sensitive data protected
- [ ] Rate limiting considered
- [ ] File uploads validated
- [ ] Errors do not leak sensitive details
- [ ] Dependencies reviewed
