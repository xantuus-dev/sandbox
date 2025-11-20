# CLAUDE.md - AI Assistant Guide

> **Last Updated:** 2025-11-20
> **Repository:** xantuus-dev/sandbox
> **Purpose:** This document provides comprehensive guidance for AI assistants working in this codebase.

---

## Table of Contents

1. [Repository Overview](#repository-overview)
2. [Codebase Structure](#codebase-structure)
3. [Development Workflows](#development-workflows)
4. [Key Conventions](#key-conventions)
5. [Testing Guidelines](#testing-guidelines)
6. [Common Tasks](#common-tasks)
7. [Important Notes](#important-notes)

---

## Repository Overview

### Project Information
- **Name:** sandbox
- **Type:** [To be determined based on future development]
- **Primary Language:** [To be determined]
- **Build System:** [To be determined]
- **Package Manager:** [To be determined]

### Purpose
This is a sandbox repository for development and experimentation.

### Key Dependencies
[To be documented as dependencies are added]

---

## Codebase Structure

### Current State
This is a fresh repository. The structure will evolve as the project develops.

### Recommended Structure
When organizing code, consider the following structure:

```
/
├── src/              # Source code
├── tests/            # Test files
├── docs/             # Documentation
├── config/           # Configuration files
├── scripts/          # Build and utility scripts
├── .github/          # GitHub workflows and templates
└── README.md         # Project documentation
```

### Important Directories
[To be documented as the project structure develops]

### Configuration Files
[To be documented as configuration is added]

---

## Development Workflows

### Branch Strategy

**Feature Branches:**
- All development should occur on feature branches
- Branch naming convention: `claude/claude-md-{session-id}`
- Current working branch: `claude/claude-md-mi7t36ftj2w0ikri-01DwdPfi8E5Rv9t63JovBpEt`

**Branch Operations:**
```bash
# Create and switch to feature branch
git checkout -b claude/claude-md-{session-id}

# Push changes
git push -u origin claude/claude-md-{session-id}
```

### Git Workflow

1. **Before Starting Work:**
   ```bash
   git status                    # Check current state
   git fetch origin             # Get latest changes
   ```

2. **Making Changes:**
   - Make focused, atomic commits
   - Write clear, descriptive commit messages
   - Use conventional commit format when possible:
     - `feat:` for new features
     - `fix:` for bug fixes
     - `docs:` for documentation
     - `refactor:` for code refactoring
     - `test:` for adding tests
     - `chore:` for maintenance tasks

3. **Committing Changes:**
   ```bash
   git add <files>
   git commit -m "type: clear description of changes"
   git push -u origin <branch-name>
   ```

4. **Network Resilience:**
   - If push/pull fails due to network errors, retry up to 4 times
   - Use exponential backoff: 2s, 4s, 8s, 16s between retries

### Code Review Process
[To be defined based on team practices]

---

## Key Conventions

### Code Style

**General Principles:**
- Write clear, self-documenting code
- Follow language-specific style guides
- Use meaningful variable and function names
- Keep functions small and focused
- Add comments for complex logic

**File Organization:**
- One primary export per file (when applicable)
- Group related functionality together
- Use index files for clean exports

### Naming Conventions

**Files:**
- Use kebab-case for file names: `user-service.js`
- Use clear, descriptive names
- Include file type in name when helpful: `user.model.js`

**Code:**
- Variables: camelCase
- Constants: UPPER_SNAKE_CASE
- Classes: PascalCase
- Functions: camelCase, verb-first naming

### Security Best Practices

**Always avoid:**
- Command injection vulnerabilities
- XSS (Cross-Site Scripting)
- SQL injection
- Hardcoded credentials
- Exposing sensitive data in logs
- Other OWASP Top 10 vulnerabilities

**When handling user input:**
- Always validate and sanitize
- Use parameterized queries
- Escape output appropriately
- Implement proper authentication/authorization

---

## Testing Guidelines

### Testing Strategy
[To be defined based on testing framework]

### Running Tests
```bash
# Run all tests
[command to be defined]

# Run specific test
[command to be defined]

# Run with coverage
[command to be defined]
```

### Test Organization
- Co-locate tests with source files OR organize in dedicated test directory
- Name test files: `*.test.js` or `*.spec.js`
- Write descriptive test names
- Follow AAA pattern: Arrange, Act, Assert

### Coverage Requirements
[To be defined based on project needs]

---

## Common Tasks

### Setting Up Development Environment

```bash
# Clone repository
git clone <repository-url>
cd sandbox

# Install dependencies
[command to be defined]

# Set up environment variables
[instructions to be defined]

# Run development server
[command to be defined]
```

### Building the Project

```bash
# Development build
[command to be defined]

# Production build
[command to be defined]
```

### Running the Application

```bash
# Local development
[command to be defined]

# Production mode
[command to be defined]
```

### Common Debugging Tasks

1. **Check logs:** [location to be defined]
2. **Debug mode:** [command to be defined]
3. **Inspect database:** [command to be defined]

---

## Important Notes

### For AI Assistants

**Task Management:**
- Always use TodoWrite tool for multi-step tasks
- Mark tasks as in_progress before starting
- Mark tasks as completed immediately after finishing
- Keep only one task in_progress at a time

**Tool Usage Best Practices:**
- Use Task tool with subagent_type=Explore for codebase exploration
- Prefer specialized tools (Read, Edit, Write) over bash commands for file operations
- Make parallel tool calls when operations are independent
- Never use bash echo for communication - output text directly

**File Operations:**
- Always Read files before editing them
- Prefer editing existing files over creating new ones
- Never create documentation files unless explicitly requested
- Use Edit tool for modifications, not sed/awk

**Code Quality:**
- Check for security vulnerabilities before completing tasks
- Write clear, maintainable code
- Follow existing patterns in the codebase
- Add appropriate error handling

**Git Operations:**
- Never commit without explicit user request
- Always check git status before committing
- Write clear commit messages following the repository's style
- Never skip hooks or use --force without permission
- Use branch names starting with 'claude/' for proper permissions

**Communication:**
- Be concise and professional
- Focus on facts over validation
- Output directly in responses, not via bash echo
- Use GitHub-flavored markdown for formatting
- Reference code locations as `file_path:line_number`

### Performance Considerations
[To be defined based on project needs]

### Known Issues
[To be documented as issues are discovered]

### External Resources
- [Link to main project documentation]
- [Link to API documentation]
- [Link to architecture diagrams]
- [Link to deployment guides]

---

## Maintenance

### Updating This Document

This document should be updated when:
- Project structure changes significantly
- New development workflows are established
- Key conventions are modified
- New tools or frameworks are adopted
- Security practices are updated

**To update:**
1. Make changes to CLAUDE.md
2. Update the "Last Updated" date at the top
3. Commit with message: `docs: update CLAUDE.md`
4. Push to repository

### Version History

- **2025-11-20:** Initial creation of CLAUDE.md for empty repository

---

## Questions or Issues?

If you encounter issues or have questions about this repository:
1. Check existing documentation in `/docs` (if it exists)
2. Review commit history for context: `git log`
3. Check for README files in specific directories
4. Consult with repository maintainers

---

**Note to Future AI Assistants:** This document is your primary guide for working in this repository. Always consult it before making significant changes. When the project structure evolves, update this document to reflect the current state. Your adherence to these guidelines ensures consistency and quality across all AI-assisted development work.
